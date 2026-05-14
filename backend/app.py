from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import csv, re, base64, logging, random, os, uuid
from pathlib import Path
from datetime import datetime
from collections import defaultdict

app = Flask(__name__, static_folder='../frontend', static_url_path='')
CORS(app)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")

# ── Fix: images are in frontend/images, not ../images ─────────────────────────
BASE_DIR     = os.path.dirname(os.path.abspath(__file__))   # backend/
FRONTEND_DIR = os.path.join(BASE_DIR, '..', 'frontend')     # frontend/
CSV_FILE     = os.path.join(BASE_DIR, 'house_plans.csv')
IMAGES_FOLDER= os.path.join(FRONTEND_DIR, 'images')         # frontend/images/

# ── CSV loader ────────────────────────────────────────────────────────────────
def load_csv(path):
    rows = []
    try:
        with open(path, newline='', encoding='utf-8-sig') as f:
            for row in csv.DictReader(f):
                rows.append({k.strip(): v.strip() for k, v in row.items()})
        logger.info(f"Loaded {len(rows)} plans")
    except Exception as e:
        logger.error(f"CSV error: {e}")
    return rows

# ── House Plan AI ─────────────────────────────────────────────────────────────
class HousePlanAI:
    def __init__(self):
        self.plans = load_csv(CSV_FILE)
        self.history = []
        self.session = {"total": 0, "sizes_viewed": []}
        self.cnt = defaultdict(int)
        self.replies = {
            'greeting': [
                "Hello! 👋 Welcome to TI House Plans. I'm ENGINex, your personal assistant!",
                "Hey there! 😊 I'm ENGINex — ready to find your perfect house plan!",
                "سڵاو! Welcome to TI House Plans! Let's find your dream home 🏡",
            ],
            'farewell': ["Goodbye! 👋 Come back anytime!", "خوا حافیز! See you soon 🌟"],
            'thanks':   ["You're welcome! 😊 Anything else?", "Happy to help! 🌟"],
            'how_are_you': ["I'm great, thanks! 😊 Ready to help you find amazing plans!"],
        }

    def vary(self, intent):
        opts = self.replies.get(intent, [])
        if not opts: return None
        r = opts[self.cnt[intent] % len(opts)]
        self.cnt[intent] += 1
        return r

    def sizes(self):
        s = set()
        for p in self.plans:
            try: s.add(int(float(p.get('Size (m²)', 0))))
            except: pass
        return sorted(s)

    def plans_by_size(self, size):
        r = []
        for p in self.plans:
            try:
                if int(float(p.get('Size (m²)', -1))) == size: r.append(p)
            except: pass
        return r

    def plans_by_range(self, mn, mx):
        r = []
        for p in self.plans:
            try:
                s = int(float(p.get('Size (m²)', -1)))
                if mn <= s <= mx: r.append(p)
            except: pass
        return r

    def stats(self):
        ss = []
        for p in self.plans:
            try: ss.append(int(float(p.get('Size (m²)', 0))))
            except: pass
        return {"total": len(self.plans), "min": min(ss), "max": max(ss), "avg": round(sum(ss)/len(ss), 1)} if ss else {}

    def img_b64(self, filename):
        if not filename: return None
        try:
            p = Path(IMAGES_FOLDER) / filename
            if p.exists():
                with open(p, 'rb') as f:
                    data = base64.b64encode(f.read()).decode()
                ext = p.suffix.lower().strip('.')
                mime = 'jpeg' if ext in ('jpg','jpeg') else 'png'
                return f"data:image/{mime};base64,{data}"
        except Exception as e:
            logger.error(f"Image error {filename}: {e}")
        return None

    def to_data(self, plans_list):
        data = []
        for i, p in enumerate(plans_list):
            data.append({
                "id": f"plan_{i}",
                "size": p.get('Size (m²)', '?'),
                "description": p.get('Description Placeholder', ''),
                "image_file": p.get('Image File', ''),
                "image_data": self.img_b64(p.get('Image File', ''))
            })
        return data

    def extract_sizes(self, text):
        nums = re.findall(r'\d+', text)
        return [int(n) for n in nums if 50 <= int(n) <= 1000]

    def intent(self, q):
        ql = q.lower()
        if any(w in ql for w in ['hi','hello','hey','سڵاو','good morning']): return 'greeting'
        if any(w in ql for w in ['bye','goodbye','خوا حافیز']): return 'farewell'
        if 'how are you' in ql: return 'how_are_you'
        if any(w in ql for w in ['thank','سوپاس']): return 'thanks'
        if any(w in ql for w in ['statistic','how many','total','average']): return 'stats'
        if 'between' in ql or 'range' in ql: return 'range'
        if any(w in ql for w in ['help','what can','guide']): return 'help'
        if any(w in ql for w in ['all size','list','available','show all']): return 'list'
        if any(w in ql for w in ['give','show','find','search','need','want','plan','m²','meter']): return 'search'
        return 'search'  # default: try to search

    def respond(self, q):
        self.session["total"] += 1
        i = self.intent(q)

        if i == 'greeting': return {"success":True,"message":self.vary('greeting')+" What can I help you with?","plans":[]}
        if i == 'farewell': return {"success":True,"message":self.vary('farewell'),"plans":[]}
        if i == 'how_are_you': return {"success":True,"message":self.vary('how_are_you'),"plans":[]}
        if i == 'thanks': return {"success":True,"message":self.vary('thanks'),"plans":[]}
        if i == 'help':
            szs = self.sizes()
            return {"success":True,"message":f"🤖 I'm ENGINex!\n\n🏠 'Give me 180m² plans'\n📊 'Show plans between 150-200m²'\n💡 'Recommend for family of 4'\n\nAvailable sizes: {', '.join(map(str,szs[:8]))}m² ... up to {szs[-1]}m²","plans":[]}
        if i == 'list':
            szs = self.sizes()
            return {"success":True,"message":"📋 All available sizes:\n"+"\n".join([f"• {s}m²" for s in szs]),"plans":[]}
        if i == 'stats':
            s = self.stats()
            return {"success":True,"message":f"📊 Plan Statistics:\n📦 Total plans: {s.get('total',0)}\n🏠 Smallest: {s.get('min','?')}m²\n🏰 Largest: {s.get('max','?')}m²\n📊 Average: {s.get('avg','?')}m²","plans":[]}
        if i == 'range':
            szs = self.extract_sizes(q)
            if len(szs) >= 2:
                plans = self.plans_by_range(min(szs), max(szs))
                data = self.to_data(plans)
                return {"success":True,"message":f"Found {len(data)} plans between {min(szs)}-{max(szs)}m² 🏠","plans":data}
        # search
        return self.search(q)

    def search(self, q):
        szs = self.extract_sizes(q)
        all_szs = self.sizes()
        if not szs:
            return {"success":False,"message":f"Please specify a size in m². Available: {', '.join(map(str,all_szs[:6]))}m² ... {all_szs[-1]}m²","plans":[]}
        matched = []
        for s in szs:
            if s in all_szs:
                matched.append(s)
            else:
                close = sorted([a for a in all_szs if abs(a-s)<=20], key=lambda x:abs(x-s))
                matched.extend(close[:2])
        matched = sorted(set(matched))
        if not matched:
            return {"success":False,"message":f"No plans found near {szs}m². Try: {', '.join(map(str,all_szs[:5]))}m²","plans":[]}
        data = []
        for s in matched:
            data.extend(self.to_data(self.plans_by_size(s)))
        msg = random.choice([
            f"Found {len(data)} plan(s) for {szs[0]}m²! 🏠",
            f"Here are {len(data)} amazing plan(s) at {szs[0]}m²! ✨",
            f"Great choice! {len(data)} plan(s) at {szs[0]}m² ready! 🌟"
        ])
        return {"success":True,"message":msg,"plans":data}

# BOQ System Prompt
BOQ_SYSTEM = """You are BOQ-AI, an expert Bill of Quantities assistant for civil and structural engineering.
You help engineers calculate quantities for construction projects based on Iraqi Engineering Standards.

KEY FORMULAS (from Kurdish/Iraqi BOQ Booklet):
1. SITE CLEARING: Area m²
2. EARTHWORK EXCAVATION: Volume m³ = Length × Width × Depth
3. PILE CONCRETE: Length m = Pile Length × Number of Piles  
4. LEAN/BLINDING CONCRETE: Area m² = L × W; deduct pile caps = π×d²/4
5. FOUNDATION: Volume m³ = L × W × Thickness (deduct openings)
6. COLUMN: Volume m³ = L × W × H × Count (base to slab underside)
7. SLAB/ROOF: Volume m³ = (L×W − Openings) × Thickness
8. SHEAR WALL: Volume m³ = L × W × Thickness (deduct doors/windows)
9. BEAM: Volume m³ = Width × Depth × Length
10. LINTEL: Volume m³ = Width × Depth × Length
11. STAIRCASE: Volume per step = Width × Riser × Tread/2
12. STEEL REBAR weight kg = Length × unit weight (kg/m):
    Ø8=0.395, Ø10=0.617, Ø12=0.888, Ø16=1.578, Ø20=2.466, Ø25=3.854, Ø32=6.313
13. BLOCK WALL: Area m² = L × H − Openings
14. KNAUF/CEILING: Area m² = L × W
15. TILE/FLOORING: Area m² = room floor area
16. PLASTER WALL: Area m² = Perimeter × H − Openings
17. PLASTER STAIRCASE: Area = (Tread+Riser) × Width × Steps
18. MARBLE/FLOORING: Area m² = room area
19. WINDOW/DOOR: count + area m²
20. WATERPROOFING/INSULATION: Area m²
21. SKIRTING: Length m = room perimeter
22. PAINT: Area m² = wall/ceiling area

Always provide step-by-step calculations, show formulas clearly, and specify units. If user gives dimensions, calculate directly. Be helpful, professional, and accurate."""

# Field Team Store
field = {"projects":[], "staff":[], "tasks":[], "reports":[]}

# Initialize AI
try:
    ai = HousePlanAI()
    logger.info(f"House Plan AI ready — {len(ai.plans)} plans, images in {IMAGES_FOLDER}")
    # Log which images exist
    img_count = len(list(Path(IMAGES_FOLDER).glob("*.png"))) if Path(IMAGES_FOLDER).exists() else 0
    logger.info(f"Found {img_count} images in {IMAGES_FOLDER}")
except Exception as e:
    logger.error(f"AI init failed: {e}")
    ai = None

# ── Static files ──────────────────────────────────────────────────────────────
@app.route('/')
def index():
    return send_from_directory(FRONTEND_DIR, 'index.html')

@app.route('/favicon.ico')
def favicon():
    return '', 204

# ── House Plan API ────────────────────────────────────────────────────────────
@app.route('/api/chat', methods=['POST'])
def chat():
    if not ai: return jsonify({"success":False,"message":"AI not initialized"}), 500
    data = request.get_json() or {}
    msg = data.get('message','').strip()
    messages = data.get('messages', [])
    custom_system = data.get('system', '').strip()
    if not msg: return jsonify({"success":False,"message":"Empty message"}), 400
    
    # If frontend sends a custom system prompt + messages, use boq_chat style AI call
    if custom_system and ANTHROPIC_API_KEY:
        try:
            import anthropic
            client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
            if not messages or messages[-1].get('content') != msg:
                messages.append({"role":"user","content":msg})
            resp = client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=1500,
                system=custom_system,
                messages=messages[-20:]
            )
            reply = resp.content[0].text
            return jsonify({"success":True,"message":reply,"plans":[]})
        except Exception as e:
            logger.error(f"AI error in chat: {e}")
    
    # Default: use the house plans AI
    resp = ai.respond(msg)
    ai.history.append({"ts":datetime.now().isoformat(),"user":msg,"bot":resp})
    return jsonify(resp)

@app.route('/api/sizes')
def get_sizes():
    return jsonify({"success":True,"sizes":ai.sizes() if ai else []})

@app.route('/api/statistics')
def get_stats():
    return jsonify({"success":True,"statistics":ai.stats() if ai else {}})

@app.route('/api/health')
def health():
    img_count = len(list(Path(IMAGES_FOLDER).glob("*"))) if Path(IMAGES_FOLDER).exists() else 0
    return jsonify({
        "status":"ok",
        "plans": len(ai.plans) if ai else 0,
        "images": img_count,
        "images_folder": str(IMAGES_FOLDER),
        "images_exist": Path(IMAGES_FOLDER).exists()
    })

@app.route('/api/reset', methods=['POST'])
def reset():
    if ai:
        ai.history = []
        ai.session = {"total":0,"sizes_viewed":[]}
    return jsonify({"success":True,"message":"Reset! 🔄"})

# ── BOQ AI API ────────────────────────────────────────────────────────────────
@app.route('/api/boq/chat', methods=['POST'])
def boq_chat():
    data = request.get_json() or {}
    user_msg = data.get('message','').strip()
    messages = data.get('messages', [])
    if not user_msg: return jsonify({"success":False,"message":"Empty message"}), 400

    messages.append({"role":"user","content":user_msg})

    # Try Anthropic first
    try:
        import anthropic
        client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
        resp = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1500,
            system=BOQ_SYSTEM,
            messages=messages[-20:]
        )
        reply = resp.content[0].text
        return jsonify({"success":True,"message":reply})
    except ImportError:
        pass  # Fall through to built-in
    except Exception as e:
        logger.error(f"Anthropic error: {e}")
        if "api_key" in str(e).lower() or "auth" in str(e).lower():
            pass  # Fall through to built-in
        else:
            return jsonify({"success":False,"message":f"AI error: {str(e)}"}), 500

    # Built-in BOQ calculator (works without anthropic)
    reply = builtin_boq(user_msg)
    return jsonify({"success":True,"message":reply,"note":"Built-in mode (install anthropic for full AI)"})

def builtin_boq(q):
    """Simple built-in BOQ calculator when anthropic is not available."""
    ql = q.lower()
    nums = [float(x) for x in re.findall(r'\d+\.?\d*', q)]

    # Foundation
    if any(w in ql for w in ['foundation','footing','bnaxa','بناغە']):
        if len(nums) >= 3:
            l,w,t = nums[0],nums[1],nums[2]
            v = l*w*t
            return f"**Foundation Concrete Volume**\n\nFormula: Volume (m³) = Length × Width × Thickness\n\n📐 L = {l}m, W = {w}m, T = {t}m\n\n✅ **Volume = {l} × {w} × {t} = {v:.2f} m³**\n\nAdd 5-10% for wastage → **{v*1.07:.2f} m³**"
        return "**Foundation Volume Formula:**\n\nVolume (m³) = Length (m) × Width (m) × Thickness (m)\n\nExample: 10×8×0.5 = 40 m³\n\nPlease provide: Length, Width, Thickness"

    # Column
    if any(w in ql for w in ['column','pillar','stoon','ستوون','پایە']):
        if len(nums) >= 4:
            l,w,h,n = nums[0],nums[1],nums[2],int(nums[3])
            v = l*w*h*n
            return f"**Column Concrete Volume**\n\nFormula: Volume (m³) = Length × Width × Height × Count\n\n📐 L={l}m, W={w}m, H={h}m, Count={n}\n\n✅ **Volume = {l} × {w} × {h} × {n} = {v:.2f} m³**"
        return "**Column Volume Formula:**\n\nVolume (m³) = Length × Width × Height × Number of Columns\n\nExample: 0.4 × 0.4 × 3 × 12 = 5.76 m³\n\nProvide: Length, Width, Height, Count"

    # Slab/Roof
    if any(w in ql for w in ['slab','roof','ceiling','سەقف','seqf']):
        if len(nums) >= 3:
            l,w,t = nums[0],nums[1],nums[2]
            v = l*w*t
            return f"**Slab/Roof Concrete Volume**\n\nFormula: Volume (m³) = Length × Width × Thickness\n\n📐 L={l}m, W={w}m, T={t}m\n\n✅ **Volume = {l} × {w} × {t} = {v:.2f} m³**\n\nRemember to deduct openings (stairs, ducts)."
        return "**Slab Volume Formula:**\n\nVolume (m³) = (Length × Width − Openings) × Thickness\n\nProvide: Length, Width, Thickness"

    # Steel/Rebar
    if any(w in ql for w in ['steel','rebar','bar','تەل','reinforc']):
        weights = {'8':0.395,'10':0.617,'12':0.888,'16':1.578,'20':2.466,'25':3.854,'32':6.313}
        result = "**Steel Rebar Weight Table:**\n\n"
        result += "Formula: Weight (kg) = Length (m) × Unit Weight (kg/m)\n\n"
        result += "| Diameter | kg/m  | Per 6m bar |\n"
        result += "|----------|-------|------------|\n"
        for d, w in weights.items():
            result += f"| Ø{d}mm    | {w:.3f} | {w*6:.2f} kg |\n"
        if len(nums) >= 2:
            dia = str(int(nums[0]))
            length = nums[1]
            if dia in weights:
                kg = weights[dia] * length
                result += f"\n✅ **Ø{dia}mm × {length}m = {kg:.2f} kg**"
        return result

    # Tile
    if any(w in ql for w in ['tile','floor','kaşi','کاشی']):
        if len(nums) >= 2:
            l,w = nums[0],nums[1]
            area = l*w
            return f"**Tile/Floor Area**\n\nFormula: Area (m²) = Length × Width\n\n📐 {l}m × {w}m = **{area:.2f} m²**\n\nAdd 10% wastage → **{area*1.10:.2f} m²**"
        return "**Tile Area Formula:**\n\nArea (m²) = Room Length × Room Width\n\nAdd 10% for cutting/wastage"

    # Plaster
    if any(w in ql for w in ['plaster','render','gach','گەچ']):
        if len(nums) >= 3:
            p,h,openings = nums[0],nums[1],nums[2] if len(nums)>2 else 0
            area = p*h - openings
            return f"**Wall Plaster Area**\n\nFormula: Area (m²) = Perimeter × Height − Openings\n\n📐 {p}m × {h}m − {openings}m² = **{area:.2f} m²**"
        return "**Plaster Formula:**\n\nArea (m²) = Wall Perimeter × Height − Door/Window Openings\n\nProvide: Perimeter, Height, Opening area"

    # Excavation
    if any(w in ql for w in ['excavat','earthwork','dig','earth','كاری زەوی']):
        if len(nums) >= 3:
            l,w,d = nums[0],nums[1],nums[2]
            v = l*w*d
            return f"**Earthwork Excavation Volume**\n\nFormula: Volume (m³) = Length × Width × Depth\n\n📐 {l}m × {w}m × {d}m = **{v:.2f} m³**\n\nBulking factor (loose soil) × 1.25 → **{v*1.25:.2f} m³**"
        return "**Excavation Formula:**\n\nVolume (m³) = Length × Width × Depth\n\nProvide: Length, Width, Depth of excavation"

    # Paint
    if any(w in ql for w in ['paint','boyax','بۆیاخ']):
        if len(nums) >= 2:
            area = nums[0]*nums[1] if len(nums)>=2 else nums[0]
            return f"**Paint Area**\n\nArea = {nums[0]} × {nums[1]} = **{nums[0]*nums[1]:.2f} m²**\n\nTypically 2 coats needed. Coverage: ~10 m²/L per coat\n\nPaint needed: **{nums[0]*nums[1]/10*2:.1f} Liters**"
        return "**Paint Formula:**\n\nArea (m²) = Wall/Ceiling area\n\nCoverage: ~10 m²/L, usually 2 coats needed"

    # Block wall
    if any(w in ql for w in ['block','wall','blok','بلۆک']):
        if len(nums) >= 2:
            l,h = nums[0],nums[1]
            area = l*h
            blocks = area / (0.4*0.2)  # standard 40×20cm block
            return f"**Block Wall**\n\nArea (m²) = Length × Height\n\n📐 {l}m × {h}m = **{area:.2f} m²**\n\nStandard blocks (40×20cm incl. mortar):\n✅ **{int(blocks*1.05)} blocks** (5% waste)\n\nDeduct doors/windows from area first."
        return "**Block Wall Formula:**\n\nArea (m²) = Wall Length × Height − Openings\n\nStandard block: 40×20cm (incl. mortar joints)"

    # General help
    return """**BOQ-AI — Bill of Quantities Calculator** 🧮

I can calculate quantities for:

| Element | Unit | Formula |
|---------|------|---------|
| Excavation | m³ | L × W × Depth |
| Foundation | m³ | L × W × Thickness |
| Column | m³ | L × W × H × Count |
| Slab/Roof | m³ | (L×W−Openings) × T |
| Beam | m³ | Width × Depth × Length |
| Block Wall | m² | L × H − Openings |
| Plaster | m² | Perimeter × H − Openings |
| Tile/Floor | m² | L × W |
| Steel Rebar | kg | Length × kg/m |
| Paint | m² | Wall area |

**Try asking:**
- "Calculate foundation volume: 10×8m, thickness 0.5m"
- "Column volume: 0.4×0.4m, height 3m, 12 columns"
- "Tile area for 5×6m room"
- "Steel rebar weight for Ø16mm, 200m length"
"""

# ── Field Team API ────────────────────────────────────────────────────────────
@app.route('/api/field/projects', methods=['GET','POST'])
def f_projects():
    if request.method=='GET': return jsonify({"success":True,"projects":field["projects"]})
    d = request.get_json() or {}
    p = {**d,"id":str(uuid.uuid4()),"created_at":datetime.now().isoformat(),"status":"active"}
    field["projects"].append(p)
    return jsonify({"success":True,"project":p})

@app.route('/api/field/projects/<pid>', methods=['PUT','DELETE'])
def f_project(pid):
    idx = next((i for i,p in enumerate(field["projects"]) if p["id"]==pid), None)
    if idx is None: return jsonify({"success":False}), 404
    if request.method=='DELETE':
        field["projects"].pop(idx); return jsonify({"success":True})
    field["projects"][idx] = {**field["projects"][idx], **(request.get_json() or {})}
    return jsonify({"success":True,"project":field["projects"][idx]})

@app.route('/api/field/staff', methods=['GET','POST'])
def f_staff():
    if request.method=='GET': return jsonify({"success":True,"staff":field["staff"]})
    d = request.get_json() or {}
    m = {**d,"id":str(uuid.uuid4()),"joined_at":datetime.now().isoformat()}
    field["staff"].append(m)
    return jsonify({"success":True,"member":m})

@app.route('/api/field/staff/<sid>', methods=['PUT','DELETE'])
def f_staff_member(sid):
    idx = next((i for i,s in enumerate(field["staff"]) if s["id"]==sid), None)
    if idx is None: return jsonify({"success":False}), 404
    if request.method=='DELETE':
        field["staff"].pop(idx); return jsonify({"success":True})
    field["staff"][idx] = {**field["staff"][idx], **(request.get_json() or {})}
    return jsonify({"success":True,"member":field["staff"][idx]})

@app.route('/api/field/tasks', methods=['GET','POST'])
def f_tasks():
    if request.method=='GET':
        pid = request.args.get('project_id')
        tasks = [t for t in field["tasks"] if not pid or t.get("project_id")==pid]
        return jsonify({"success":True,"tasks":tasks})
    d = request.get_json() or {}
    t = {**d,"id":str(uuid.uuid4()),"created_at":datetime.now().isoformat(),"status":d.get("status","pending")}
    field["tasks"].append(t)
    return jsonify({"success":True,"task":t})

@app.route('/api/field/tasks/<tid>', methods=['PUT','DELETE'])
def f_task(tid):
    idx = next((i for i,t in enumerate(field["tasks"]) if t["id"]==tid), None)
    if idx is None: return jsonify({"success":False}), 404
    if request.method=='DELETE':
        field["tasks"].pop(idx); return jsonify({"success":True})
    field["tasks"][idx] = {**field["tasks"][idx], **(request.get_json() or {})}
    return jsonify({"success":True,"task":field["tasks"][idx]})

@app.route('/api/field/reports', methods=['GET','POST'])
def f_reports():
    if request.method=='GET': return jsonify({"success":True,"reports":field["reports"]})
    d = request.get_json() or {}
    r = {**d,"id":str(uuid.uuid4()),"submitted_at":datetime.now().isoformat()}
    field["reports"].append(r)
    return jsonify({"success":True,"report":r})

@app.route('/api/field/summary')
def f_summary():
    tasks = field["tasks"]
    return jsonify({"success":True,"summary":{
        "total_projects":len(field["projects"]),
        "total_staff":len(field["staff"]),
        "total_tasks":len(tasks),
        "pending":sum(1 for t in tasks if t.get("status")=="pending"),
        "in_progress":sum(1 for t in tasks if t.get("status")=="in_progress"),
        "completed":sum(1 for t in tasks if t.get("status")=="completed"),
        "total_reports":len(field["reports"])
    }})

@app.errorhandler(404)
def not_found(e): return jsonify({"success":False,"message":"Not found"}), 404
@app.errorhandler(500)
def server_err(e): return jsonify({"success":False,"message":"Server error"}), 500

if __name__ == '__main__':
    print("="*60)
    print("🚀 TI Platform Backend")
    print("="*60)
    print(f"📁 CSV:    {CSV_FILE}")
    print(f"🖼️  Images: {IMAGES_FOLDER}")
    print(f"📦 Plans:  {len(ai.plans) if ai else 0}")
    img_count = len(list(Path(IMAGES_FOLDER).glob("*"))) if Path(IMAGES_FOLDER).exists() else 0
    print(f"🖼️  Image files found: {img_count}")
    print(f"🤖 BOQ AI: Built-in mode (add ANTHROPIC_API_KEY env var for Claude)")
    print("="*60)
    print("🌐 Open: http://localhost:5000")
    print("="*60)
    app.run(debug=True, host='0.0.0.0', port=5000)
