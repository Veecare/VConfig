# app.py
import streamlit as st
import re
import random
from typing import Dict, List, Tuple

st.set_page_config(page_title="Interactive spdf Game (Z=10–40)", layout="wide")

# -------------------------------
# Data: Elements 10–40
# -------------------------------
NOBLE_GAS_EXPANSIONS = {
    "He": "1s2",
    "Ne": "1s2 2s2 2p6",
    "Ar": "1s2 2s2 2p6 3s2 3p6",
    "Kr": "1s2 2s2 2p6 3s2 3p6 4s2 3d10 4p6",
}

ELEMENTS = [
    (10, "Ne", "Neon", "2s2 2p6", "He"),
    (11, "Na", "Sodium", "3s1", "Ne"),
    (12, "Mg", "Magnesium", "3s2", "Ne"),
    (13, "Al", "Aluminum", "3s2 3p1", "Ne"),
    (14, "Si", "Silicon", "3s2 3p2", "Ne"),
    (15, "P", "Phosphorus", "3s2 3p3", "Ne"),
    (16, "S", "Sulfur", "3s2 3p4", "Ne"),
    (17, "Cl", "Chlorine", "3s2 3p5", "Ne"),
    (18, "Ar", "Argon", "3s2 3p6", "Ne"),
    (19, "K", "Potassium", "4s1", "Ar"),
    (20, "Ca", "Calcium", "4s2", "Ar"),
    (21, "Sc", "Scandium", "3d1 4s2", "Ar"),
    (22, "Ti", "Titanium", "3d2 4s2", "Ar"),
    (23, "V", "Vanadium", "3d3 4s2", "Ar"),
    (24, "Cr", "Chromium", "3d5 4s1", "Ar"),
    (25, "Mn", "Manganese", "3d5 4s2", "Ar"),
    (26, "Fe", "Iron", "3d6 4s2", "Ar"),
    (27, "Co", "Cobalt", "3d7 4s2", "Ar"),
    (28, "Ni", "Nickel", "3d8 4s2", "Ar"),
    (29, "Cu", "Copper", "3d10 4s1", "Ar"),
    (30, "Zn", "Zinc", "3d10 4s2", "Ar"),
    (31, "Ga", "Gallium", "3d10 4s2 4p1", "Ar"),
    (32, "Ge", "Germanium", "3d10 4s2 4p2", "Ar"),
    (33, "As", "Arsenic", "3d10 4s2 4p3", "Ar"),
    (34, "Se", "Selenium", "3d10 4s2 4p4", "Ar"),
    (35, "Br", "Bromine", "3d10 4s2 4p5", "Ar"),
    (36, "Kr", "Krypton", "3d10 4s2 4p6", "Ar"),
    (37, "Rb", "Rubidium", "5s1", "Kr"),
    (38, "Sr", "Strontium", "5s2", "Kr"),
    (39, "Y", "Yttrium", "4d1 5s2", "Kr"),
    (40, "Zr", "Zirconium", "4d2 5s2", "Kr"),
]

EL_BY_Z = {z: {"symbol": sym, "name": name, "core": core, "tail": tail} 
           for z, sym, name, tail, core in ELEMENTS}
Z_RANGE = list(range(10, 41))
SUBSHELL_ORDER = ["1s", "2s", "2p", "3s", "3p", "4s", "3d", "4p", "5s", "4d"]
CAPACITY = {"s": 2, "p": 6, "d": 10}

# -------------------------------
# Utility Functions
# -------------------------------
def _join(parts: List[str]) -> str:
    return " ".join([p for p in parts if p])

def expand_full_from_condensed(core: str, tail: str) -> str:
    base = NOBLE_GAS_EXPANSIONS[core]
    return _join([base, tail]).strip()

def config_string_to_dict(config: str) -> Dict[str, int]:
    clean = config.replace(",", " ").replace("+", " ").replace("•", " ").strip()
    clean = re.sub(r"\[[^\]]+\]", " ", clean)
    parts = [p for p in clean.split() if p]
    cfg: Dict[str,int] = {}
    for token in parts:
        m = re.fullmatch(r"([1-5][spdf])\s*([0-9]{1,2})", token, flags=re.IGNORECASE)
        if m:
            orb = m.group(1).lower()
            n_e = int(m.group(2))
            cfg[orb] = cfg.get(orb,0)+n_e
    return cfg

def extract_core_symbol(config: str) -> str:
    m = re.search(r"\[([A-Za-z]{1,2})\]", config)
    if not m: return ""
    sym = m.group(1).capitalize()
    return sym if sym in NOBLE_GAS_EXPANSIONS else ""

def full_config_reference(z: int) -> str:
    info = EL_BY_Z[z]
    return expand_full_from_condensed(info["core"], info["tail"])

def condensed_reference(z: int) -> Tuple[str, str]:
    info = EL_BY_Z[z]
    return info["core"], info["tail"]

def compare_full(user: str, z: int) -> Tuple[bool,str]:
    ref = full_config_reference(z)
    u = config_string_to_dict(user)
    r = config_string_to_dict(ref)
    ok = u==r and len(u)>0
    return ok, f"Expected full configuration:\n`{ref}`"

def compare_condensed(user: str, z: int) -> Tuple[bool,str]:
    ref_core, ref_tail = condensed_reference(z)
    user_core = extract_core_symbol(user)
    u_tail_dict = config_string_to_dict(user)
    r_tail_dict = config_string_to_dict(ref_tail)
    core_ok = (user_core==ref_core)
    tail_ok = (u_tail_dict==r_tail_dict)
    return core_ok and tail_ok and len(u_tail_dict)>0, f"Expected condensed configuration:\n`[{ref_core}] {ref_tail}`"

def subshell_fill_to_boxes(e_count:int, shell_type:str)->List[str]:
    boxes={"s":1,"p":3,"d":5}[shell_type]
    up=min(e_count,boxes)
    remaining=e_count-up
    down=[0]*boxes
    up_arr=[1 if i<up else 0 for i in range(boxes)]
    i=0
    while remaining>0 and i<boxes:
        down[i]=1
        remaining-=1
        i+=1
    cells=[]
    for i in range(boxes):
        if up_arr[i] and down[i]: cells.append("↑↓")
        elif up_arr[i]: cells.append("↑ ")
        elif down[i]: cells.append(" ↓")
        else: cells.append("  ")
    return cells

def unpaired_from_subshell(e_count:int, shell_type:str)->int:
    boxes={"s":1,"p":3,"d":5}[shell_type]
    if e_count<=boxes: return e_count
    paired=e_count-boxes
    return max(0,boxes-paired)

def diagram_from_config_dict(cfg:Dict[str,int])->Tuple[str,int]:
    lines=[]
    total_unpaired=0
    for subshell in SUBSHELL_ORDER:
        if subshell in cfg and cfg[subshell]>0:
            n=cfg[subshell]
            shell_type=subshell[-1]
            cells=subshell_fill_to_boxes(n,shell_type)
            unp=unpaired_from_subshell(n,shell_type)
            total_unpaired+=unp
            if shell_type=="s":
                line=f"{subshell:<3} |{cells[0]}|   ({n}e⁻, unpaired={unp})"
            elif shell_type=="p":
                line=f"{subshell:<3} |{cells[0]}| |{cells[1]}| |{cells[2]}|   ({n}e⁻, unpaired={unp})"
            else:
                line=f"{subshell:<3} |{cells[0]}| |{cells[1]}| |{cells[2]}| |{cells[3]}| |{cells[4]}|   ({n}e⁻, unpaired={unp})"
            lines.append(line)
    return "\n".join(lines),total_unpaired

def orbital_reference(z:int)->Tuple[str,int]:
    cfg=config_string_to_dict(full_config_reference(z))
    return diagram_from_config_dict(cfg)

def init_state():
    defaults={"mode_full_z":10,"mode_cond_z":10,"mode_orb_z":10}
    for k,v in defaults.items():
        if k not in st.session_state: st.session_state[k]=v

def pick_next(current_z:int)->int:
    nxt=current_z+1
    return 10 if nxt>40 else nxt

# -------------------------------
# Sidebar
# -------------------------------
st.sidebar.title("Electron Configurations")
page = st.sidebar.radio("Navigate", ["Orbital Game","Practice Mode","Assessment"])

# -------------------------------
# Main App
# -------------------------------
if page=="Orbital Game":
    init_state()
    st.title("🎮 Interactive spdf Game (Z=10–40)")

    z=st.session_state["mode_full_z"]
    info=EL_BY_Z[z]
    st.subheader(f"Element: {info['name']} ({info['symbol']})")
    ans_full=st.text_input("Full configuration:",key="full_answer")
    ans_cond=st.text_input("Condensed configuration:",key="cond_answer")
    diagram, unpaired=orbital_reference(z)
    st.text(diagram)
    guess=st.text_input("Unpaired electrons?",key="orb_answer")

    if st.button("Check Answers"):
        ok,_=compare_full(ans_full,z)
        st.success("✅ Full Config Correct!") if ok else st.error("❌ Full Config Wrong")
        ok,_=compare_condensed(ans_cond,z)
        st.success("✅ Condensed Config Correct!") if ok else st.error("❌ Condensed Config Wrong")
        try:
            val=int(guess)
            if val==unpaired: st.success("✅ Unpaired Electrons Correct!")
            else: st.error(f"❌ Unpaired Electrons = {unpaired}")
        except:
            st.error("Enter integer for unpaired electrons.")

    if st.button("Next Element"):
        st.session_state["mode_full_z"]=pick_next(z)
        st.session_state["mode_cond_z"]=pick_next(z)
        st.session_state["mode_orb_z"]=pick_next(z)

elif page=="Practice Mode":
    st.title("📝 Practice Orbital Filling")
    st.write("Use Aufbau principle and Hund's rule to fill orbitals step by step.")

    init_state()
    if "practice_element" not in st.session_state:
        st.session_state.practice_z = random.choice(Z_RANGE)
    z = st.session_state.practice_z
    element = EL_BY_Z[z]

    st.subheader(f"Practice: {element['name']} ({element['symbol']})")
    st.write(f"Atomic number: {z}")
    
    step_answer = st.text_input("Next orbital to fill (e.g., 3p6):", key="practice_step")
    
    full_config = full_config_reference(z)
    
    if st.button("Check Step", key="check_step"):
        if step_answer.strip() in full_config:
            st.success("✅ Correct step!")
        else:
            st.error(f"❌ Not correct. Hint: Look at Aufbau filling order.")
    
    if st.button("Next Element", key="practice_next"):
        st.session_state.practice_z = pick_next(z)
        st.session_state.practice_step = ""
        st.experimental_rerun()

elif page=="Assessment":
    st.title("📚 IB-style Assessment")
    st.write("Answer the 10 questions. Click 'Show Mark Scheme' for solutions.")

    questions=[
        ("1. Full config of chlorine","1s2 2s2 2p6 3s2 3p5"),
        ("2. Condensed config of calcium","[Ar] 4s2"),
        ("3. Orbital diagram of iron","[Ar] 4s2 3d6"),
        ("4. Why copper is 4s1 3d10?","Fully filled d10 more stable"),
        ("5. Full config of zinc","1s2 2s2 2p6 3s2 3p6 4s2 3d10"),
        ("6. Which element has [Ar] 4s2 3d2?","Titanium (Ti)"),
        ("7. Compare Br vs Cl","Br: [Ar] 4s2 3d10 4p5 vs Cl: [Ne] 3s2 3p5"),
        ("8. Predict Zr config and why 5s fills before 4d","[Kr] 5s2 4d2 due to lower 5s energy"),
        ("9. Last orbital filled in Fe","3d"),
        ("10. Why transition metals have variable oxidation states","4s & 3d close in energy, electrons lost from both")
    ]

    for q, ans in questions:
        st.subheader(q)
        user_ans=st.text_area("Your Answer:",key=q)
        if st.button(f"Show Mark Scheme {q}"):
            st.markdown(f"**Mark Scheme:** {ans}")
