
import streamlit as st
import pandas as pd
from difflib import get_close_matches
from math import radians, sin, cos, sqrt, atan2
from datetime import datetime, timedelta

st.set_page_config(page_title="DawaFinder Egypt", page_icon="💊", layout="wide")

# -----------------------------
# Demo data
# -----------------------------
MEDICINES = [
    {"brand":"Augmentin","generic":"Amoxicillin / Clavulanate","strength":"1 g","form":"Tablets",
     "aliases":["augmentin","augmenten","ogmintin","اوجمنتين","أوجمنتين","اوجمنتين 1 جرام","اوجمنتين ١ جرام"]},
    {"brand":"Panadol","generic":"Paracetamol","strength":"500 mg","form":"Tablets",
     "aliases":["panadol","panadol 500","بنادول","بانادول"]},
    {"brand":"Concor","generic":"Bisoprolol","strength":"5 mg","form":"Tablets",
     "aliases":["concor","concor 5","كونكور","كونكور ٥"]},
    {"brand":"Brufen","generic":"Ibuprofen","strength":"400 mg","form":"Tablets",
     "aliases":["brufen","brufen 400","بروفين","بروفين ٤٠٠"]},
    {"brand":"Cataflam","generic":"Diclofenac Potassium","strength":"50 mg","form":"Tablets",
     "aliases":["cataflam","كاتافلام"]},
    {"brand":"Voltaren","generic":"Diclofenac Sodium","strength":"50 mg","form":"Tablets",
     "aliases":["voltaren","فولتارين"]},
    {"brand":"Antinal","generic":"Nifuroxazide","strength":"200 mg","form":"Capsules",
     "aliases":["antinal","انتينال","أنتينال"]},
    {"brand":"Flagyl","generic":"Metronidazole","strength":"500 mg","form":"Tablets",
     "aliases":["flagyl","فلاجيل"]},
    {"brand":"Zyrtec","generic":"Cetirizine","strength":"10 mg","form":"Tablets",
     "aliases":["zyrtec","زيرتك"]},
    {"brand":"Claritin","generic":"Loratadine","strength":"10 mg","form":"Tablets",
     "aliases":["claritin","كلاريتين"]},
]

PHARMACIES = [
    {"name":"Nile Care Pharmacy - Nasr City","area":"Nasr City","lat":30.0566,"lon":31.3301,"phone":"0100 111 1001"},
    {"name":"Al Shifa Pharmacy - Nasr City","area":"Nasr City","lat":30.0610,"lon":31.3430,"phone":"0100 111 1002"},
    {"name":"Cairo Health Pharmacy - Heliopolis","area":"Heliopolis","lat":30.0910,"lon":31.3220,"phone":"0100 111 1003"},
    {"name":"Green Cross Pharmacy - Maadi","area":"Maadi","lat":29.9602,"lon":31.2569,"phone":"0100 111 1004"},
    {"name":"City Med Pharmacy - Dokki","area":"Dokki","lat":30.0380,"lon":31.2120,"phone":"0100 111 1005"},
    {"name":"Care Plus Pharmacy - Mohandessin","area":"Mohandessin","lat":30.0530,"lon":31.2000,"phone":"0100 111 1006"},
    {"name":"New Cairo Pharmacy - Fifth Settlement","area":"New Cairo","lat":30.0300,"lon":31.4700,"phone":"0100 111 1007"},
    {"name":"Hope Pharmacy - Heliopolis","area":"Heliopolis","lat":30.1000,"lon":31.3300,"phone":"0100 111 1008"},
]

AREA_COORDS = {
    "Nasr City": (30.0566,31.3301),
    "Heliopolis": (30.0910,31.3220),
    "Maadi": (29.9602,31.2569),
    "Dokki": (30.0380,31.2120),
    "Mohandessin": (30.0530,31.2000),
    "New Cairo": (30.0300,31.4700),
}

def init_inventory():
    rows = []
    now = datetime.now()
    qty_seed = {
        "Nile Care Pharmacy - Nasr City":{"Augmentin":6,"Panadol":20,"Concor":5,"Brufen":10},
        "Al Shifa Pharmacy - Nasr City":{"Augmentin":2,"Panadol":12,"Concor":0,"Brufen":8},
        "Cairo Health Pharmacy - Heliopolis":{"Augmentin":0,"Panadol":15,"Concor":9,"Brufen":2},
        "Green Cross Pharmacy - Maadi":{"Augmentin":4,"Panadol":0,"Concor":3,"Brufen":12},
        "City Med Pharmacy - Dokki":{"Augmentin":1,"Panadol":11,"Concor":7,"Brufen":0},
        "Care Plus Pharmacy - Mohandessin":{"Augmentin":5,"Panadol":8,"Concor":4,"Brufen":6},
        "New Cairo Pharmacy - Fifth Settlement":{"Augmentin":9,"Panadol":18,"Concor":2,"Brufen":5},
        "Hope Pharmacy - Heliopolis":{"Augmentin":3,"Panadol":6,"Concor":0,"Brufen":9},
    }
    for p in PHARMACIES:
        for m in MEDICINES:
            qty = qty_seed.get(p["name"],{}).get(m["brand"], (hash(p["name"]+m["brand"]) % 10))
            mins = abs(hash(m["brand"]+p["area"])) % 180
            rows.append({
                "pharmacy":p["name"], "medicine":m["brand"], "strength":m["strength"],
                "quantity":int(qty), "last_updated": now - timedelta(minutes=mins)
            })
    return pd.DataFrame(rows)

if "inventory" not in st.session_state:
    st.session_state.inventory = init_inventory()

# -----------------------------
# Helpers
# -----------------------------
def normalize_text(s):
    s = s.lower().strip()
    trans = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
    return s.translate(trans)

def parse_query(query, location=None):
    q = normalize_text(query)
    candidates = {}
    for m in MEDICINES:
        terms = [m["brand"].lower()] + [normalize_text(a) for a in m["aliases"]]
        score = 0
        for t in terms:
            if t in q or q in t:
                score = max(score, 100)
            else:
                match = get_close_matches(q, terms, n=1, cutoff=0.45)
                if match:
                    score = max(score, 70)
        if score:
            candidates[m["brand"]] = score
    med = None
    if candidates:
        best = max(candidates, key=candidates.get)
        med = next(x for x in MEDICINES if x["brand"] == best)
    else:
        all_terms = []
        map_term = {}
        for m in MEDICINES:
            for t in [m["brand"]] + m["aliases"]:
                nt = normalize_text(t)
                all_terms.append(nt); map_term[nt] = m
        words = q.split()
        for size in [4,3,2,1]:
            found = False
            for i in range(len(words)-size+1):
                chunk = " ".join(words[i:i+size])
                mt = get_close_matches(chunk, all_terms, n=1, cutoff=0.55)
                if mt:
                    med = map_term[mt[0]]
                    found = True
                    break
            if found: break

    detected_location = location
    arabic_areas = {
        "مدينة نصر":"Nasr City","مصر الجديدة":"Heliopolis","المعادي":"Maadi",
        "الدقي":"Dokki","المهندسين":"Mohandessin","التجمع":"New Cairo","القاهرة الجديدة":"New Cairo"
    }
    for ar,en in arabic_areas.items():
        if normalize_text(ar) in q:
            detected_location = en
    for area in AREA_COORDS:
        if area.lower() in q:
            detected_location = area

    return med, detected_location or "Nasr City"

def distance_km(lat1, lon1, lat2, lon2):
    R=6371
    dlat=radians(lat2-lat1); dlon=radians(lon2-lon1)
    a=sin(dlat/2)**2+cos(radians(lat1))*cos(radians(lat2))*sin(dlon/2)**2
    return R*2*atan2(sqrt(a),sqrt(1-a))

def availability_label(qty):
    if qty <= 0: return "🔴 Out of Stock"
    if qty <= 2: return "🟡 Low Stock"
    return "🟢 Available"

def results_for(medicine, area):
    inv = st.session_state.inventory
    pmap = {p["name"]:p for p in PHARMACIES}
    ulat, ulon = AREA_COORDS.get(area, AREA_COORDS["Nasr City"])
    rows = inv[(inv.medicine==medicine["brand"]) & (inv.strength==medicine["strength"])].copy()
    rows["distance_km"] = rows["pharmacy"].map(lambda n: distance_km(ulat,ulon,pmap[n]["lat"],pmap[n]["lon"]))
    rows["status_order"] = rows["quantity"].map(lambda q: 0 if q>2 else (1 if q>0 else 2))
    rows["freshness"] = rows["last_updated"].map(lambda x: (datetime.now()-x).total_seconds())
    rows = rows.sort_values(["status_order","distance_km","freshness"])
    return rows

# -----------------------------
# UI
# -----------------------------
st.title("💊 DawaFinder Egypt")
st.caption("Find your medicine. Find the nearest pharmacy. | دور على دواك واعرف أقرب صيدلية متوفر فيها")

tab1, tab2, tab3 = st.tabs(["🔎 Find Medicine", "🏪 Pharmacy Portal", "ℹ️ About"])

with tab1:
    st.subheader("Search for a medicine")
    col1, col2 = st.columns([2,1])
    with col1:
        query = st.text_input("Medicine or natural-language request", value="عايز اوجمنتين ١ جرام في مدينة نصر")
    with col2:
        location = st.selectbox("Area", list(AREA_COORDS.keys()), index=0)

    if st.button("Find Medicine", type="primary", use_container_width=True):
        med, detected_location = parse_query(query, location)
        st.session_state["parsed_med"] = med
        st.session_state["parsed_location"] = detected_location

    med = st.session_state.get("parsed_med")
    detected_location = st.session_state.get("parsed_location")
    if med:
        st.info("🤖 AI interpreted your request")
        c1,c2,c3,c4 = st.columns(4)
        c1.metric("Medicine", med["brand"])
        c2.metric("Generic", med["generic"])
        c3.metric("Strength", med["strength"])
        c4.metric("Location", detected_location)

        if st.button("Yes, Search Pharmacies", use_container_width=True):
            st.session_state["show_results"] = True

        if st.session_state.get("show_results"):
            rows = results_for(med, detected_location)
            available_count = int((rows.quantity > 0).sum())
            st.success(f"{available_count} pharmacies currently show stock for {med['brand']} {med['strength']}.")

            map_rows = []
            pmap = {p["name"]:p for p in PHARMACIES}
            for _,r in rows.iterrows():
                p = pmap[r["pharmacy"]]
                map_rows.append({"lat":p["lat"],"lon":p["lon"]})
            st.map(pd.DataFrame(map_rows))

            for _,r in rows.iterrows():
                p = pmap[r["pharmacy"]]
                with st.container(border=True):
                    left,right = st.columns([3,1])
                    with left:
                        st.markdown(f"### {p['name']}")
                        st.write(f"**{availability_label(int(r['quantity']))}**")
                        st.write(f"Stock: **{int(r['quantity'])} packs**  |  Distance: **{r['distance_km']:.1f} km**")
                        mins = int((datetime.now()-r["last_updated"]).total_seconds()/60)
                        st.caption(f"Inventory updated {mins} minutes ago")
                    with right:
                        st.write(f"📞 {p['phone']}")
                        st.link_button("Directions", f"https://www.google.com/maps/search/?api=1&query={p['lat']},{p['lon']}", use_container_width=True)

            st.warning("DawaFinder helps locate medicines and does not provide medical advice. Always follow your physician's prescription and consult a licensed pharmacist regarding medication alternatives.")
    elif st.session_state.get("parsed_med") is None and "parsed_med" in st.session_state:
        st.error("I couldn't identify the medicine. Try a brand name such as Augmentin, Panadol, Concor, or Brufen.")

with tab2:
    st.subheader("Pharmacy Inventory Portal")
    selected_pharmacy = st.selectbox("Select pharmacy", [p["name"] for p in PHARMACIES])
    inv = st.session_state.inventory
    filt = inv[inv.pharmacy == selected_pharmacy].copy().reset_index()
    edited = st.data_editor(
        filt[["medicine","strength","quantity"]],
        use_container_width=True,
        num_rows="fixed",
        column_config={"quantity": st.column_config.NumberColumn("Stock", min_value=0, step=1)}
    )
    if st.button("Save Inventory Changes", type="primary"):
        for i,row in edited.iterrows():
            idx = filt.loc[i,"index"]
            st.session_state.inventory.loc[idx,"quantity"] = int(row["quantity"])
            st.session_state.inventory.loc[idx,"last_updated"] = datetime.now()
        st.success("Inventory updated. Customer search results will reflect the new stock immediately.")

with tab3:
    st.subheader("About the MVP")
    st.markdown("""
**DawaFinder Egypt** is a demonstration of an AI-enabled medicine availability service for Egypt.

### MVP capabilities
- Understands simple Arabic and English medicine requests.
- Normalizes common spelling variations.
- Searches simulated pharmacy inventory.
- Ranks pharmacies by stock availability and distance.
- Lets pharmacy staff update inventory in real time.

### AI role
The current prototype simulates the NLP/AI interpretation layer using medicine aliases and fuzzy matching.  
The architecture can later be upgraded to use a production LLM or dedicated NLP model.

### Important
This prototype does **not** diagnose, prescribe, recommend dosage, or recommend substitute medication.
""")
