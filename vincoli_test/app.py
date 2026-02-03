import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
sys.path.append(str(ROOT_DIR))

import streamlit as st
from models.qiir111 import validate_qiir111



# assicura che la root del progetto sia nel PYTHONPATH
ROOT_DIR = Path(__file__).resolve().parent
sys.path.append(str(ROOT_DIR))

import streamlit as st
import pandas as pd
from io import BytesIO

from models.qiir111 import validate_qiir111


# =====================================================
# CONFIG (prima di qualunque st.*)
# =====================================================
st.set_page_config(page_title="QIIR – Validatore Vincoli", layout="wide")


# =====================================================
# UTILS FORMATO IT
# =====================================================
def euro_it(x: float) -> str:
    s = f"{x:,.2f}"
    s = s.replace(",", "X").replace(".", ",").replace("X", ".")
    return f"€ {s}"


def build_excel(model: str, costs: dict, result: dict) -> BytesIO:
    output = BytesIO()

    df_input = pd.DataFrame([{
        "Modello": model,
        **costs,
        "Totale progetto": result.get("totale", 0.0)
    }])

    rows = []
    for c in result.get("checks", []):
        rows.append({
            "Esito": "OK" if c["passed"] else "KO",
            "Vincolo": c["title"],
            "Campo": c["field"] or "",
            "Valore inserito (€)": float(c["current"]) if c["current"] is not None else None,
            "Limite (€)": float(c["limit"]) if c["limit"] is not None else None,
            "Scostamento (€)": float(c["delta"]) if c["delta"] is not None else None,
            "Suggerimento (€)": float(c["suggestion"]) if c["suggestion"] is not None else None,
            "Nota": c.get("note", "")
        })
    df_checks = pd.DataFrame(rows)

    sugg = result.get("suggestions", {})
    df_sugg = pd.DataFrame([{"Campo": k, "Valore suggerito (€)": v} for k, v in sugg.items()])

    with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
        df_input.to_excel(writer, sheet_name="Input", index=False)
        df_checks.to_excel(writer, sheet_name="Esito_vincoli", index=False)
        df_sugg.to_excel(writer, sheet_name="Suggerimenti", index=False)

        workbook = writer.book
        money_fmt = workbook.add_format({"num_format": u'€ #,##0.00'})
        header_fmt = workbook.add_format({"bold": True, "bg_color": "#E6EEF8"})

        for sheet_name, df in [("Input", df_input), ("Esito_vincoli", df_checks), ("Suggerimenti", df_sugg)]:
            ws = writer.sheets[sheet_name]
            for col, colname in enumerate(df.columns):
                ws.write(0, col, colname, header_fmt)
                ws.set_column(col, col, 26)

        ws2 = writer.sheets["Esito_vincoli"]
        for idx, name in enumerate(df_checks.columns):
            if "€" in name:
                ws2.set_column(idx, idx, 22, money_fmt)

        ws1 = writer.sheets["Input"]
        for idx, name in enumerate(df_input.columns):
            if name != "Modello":
                ws1.set_column(idx, idx, 22, money_fmt)

        ws3 = writer.sheets["Suggerimenti"]
        for idx, name in enumerate(df_sugg.columns):
            if "€" in name:
                ws3.set_column(idx, idx, 22, money_fmt)

    output.seek(0)
    return output


# =====================================================
# CALLBACK: applica suggerimenti (ok Streamlit)
# =====================================================
def apply_suggestions():
    sugg = st.session_state.get("pending_suggestions", {})
    for k, v in sugg.items():
        st.session_state[k] = float(v)

    # ricalcolo immediato così aggiorna anche vincoli e totale
    costs_now = {k: float(st.session_state.get(k, 0.0)) for k in ["A2","B1","C1","D1","D2","E1","F1"]}
    st.session_state.last_costs = costs_now
    st.session_state.last_result = validate_qiir111(costs_now)
    st.session_state.pending_suggestions = st.session_state.last_result.get("suggestions", {})


# =====================================================
# STILE PA BLU (LIGHT)
# =====================================================
st.markdown("""
<style>
h1, h2, h3 { color: #003366 !important; font-weight: 700; }
section[data-testid="stSidebar"] { background: #F2F6FC !important; border-right: 1px solid #D6E0EF; }
div[data-testid="metric-container"] { background:#fff; border:1px solid #D6E0EF; border-radius:10px; padding:14px; }
div[data-testid="stDataFrame"] { border:1px solid #D6E0EF; border-radius:10px; overflow:hidden; }
thead tr th { background:#E6EEF8 !important; color:#003366 !important; font-weight:700 !important; }
tbody tr:nth-child(even) { background:#F8FAFD !important; }
tbody tr:hover { background:#EAF1FB !important; }
</style>
""", unsafe_allow_html=True)


# =====================================================
# STATO
# =====================================================
if "last_result" not in st.session_state:
    st.session_state.last_result = None
if "last_costs" not in st.session_state:
    st.session_state.last_costs = None
if "pending_suggestions" not in st.session_state:
    st.session_state.pending_suggestions = {}


# =====================================================
# UI
# =====================================================
st.title("CLASSE_TOOL- Validatore vincoli economici – QIIR")
st.caption("Inserisci gli importi, verifica i vincoli e (se necessario) applica i suggerimenti con un click.")

with st.sidebar:
    st.header("Parametri")
    model = st.selectbox("Modello", ["QIIR111", "QIIR112", "QIIR113B", "QIIR143"], index=0)

    colA, colB = st.columns(2)
    with colA:
        if st.button("🔄 Reset", use_container_width=True):
            for k in ["A2","B1","C1","D1","D2","E1","F1"]:
                if k in st.session_state:
                    del st.session_state[k]
            st.session_state.last_result = None
            st.session_state.last_costs = None
            st.session_state.pending_suggestions = {}
            st.rerun()

    with colB:
        if st.button("🧪 Esempio", use_container_width=True):
            st.session_state["A2"] = 2_000_000.00
            st.session_state["B1"] = 6_000_000.00
            st.session_state["C1"] = 1_000_000.00
            st.session_state["D1"] = 5_500_000.00
            st.session_state["D2"] = 400_000.00
            st.session_state["E1"] = 500_000.00
            st.session_state["F1"] = 300_000.00
            st.rerun()

if model != "QIIR111":
    st.info("Questo modello non è ancora implementato. Per ora è attivo QIIR111.")
    st.stop()


# =====================================================
# RIEPILOGO VISIVO (OPZIONE B)
# =====================================================
st.subheader("Riepilogo importi (formato €)")
r1, r2, r3, r4 = st.columns(4)
r1.metric("A2", euro_it(float(st.session_state.get("A2", 0.0))))
r2.metric("B1", euro_it(float(st.session_state.get("B1", 0.0))))
r3.metric("C1", euro_it(float(st.session_state.get("C1", 0.0))))
r4.metric("D1", euro_it(float(st.session_state.get("D1", 0.0))))

r5, r6, r7, r8 = st.columns(4)
r5.metric("D2", euro_it(float(st.session_state.get("D2", 0.0))))
r6.metric("E1", euro_it(float(st.session_state.get("E1", 0.0))))
r7.metric("F1", euro_it(float(st.session_state.get("F1", 0.0))))
tot_preview = sum(float(st.session_state.get(k, 0.0)) for k in ["A2","B1","C1","D1","D2","E1","F1"])
r8.metric("Totale (preview)", euro_it(tot_preview))

st.divider()


# =====================================================
# FORM INPUT (con bottone verifica)
# =====================================================
st.subheader("Inserimento costi – QIIR111")

with st.form("cost_form", clear_on_submit=False):
    c1, c2 = st.columns(2)

    with c1:
        st.number_input("A2 – Personale Infrastruttura (€)", min_value=0.0, step=10000.0, format="%.2f", key="A2")
        st.number_input("B1 – Macchinari, Strumentazione e Attrezzature (€)", min_value=0.0, step=10000.0, format="%.2f", key="B1")
        st.number_input("C1 – Open Access (€)", min_value=0.0, step=10000.0, format="%.2f", key="C1")
        st.number_input("D1 – Impianti (€)", min_value=0.0, step=10000.0, format="%.2f", key="D1")

    with c2:
        st.number_input("D2 – Progettazione (€)", min_value=0.0, step=10000.0, format="%.2f", key="D2")
        st.number_input("E1 – Spese Generali (€)", min_value=0.0, step=10000.0, format="%.2f", key="E1")
        st.number_input("F1 – Comunicazione (€)", min_value=0.0, step=10000.0, format="%.2f", key="F1")

    submitted = st.form_submit_button("🔍 Verifica vincoli")


def get_costs_from_state() -> dict:
    return {k: float(st.session_state.get(k, 0.0)) for k in ["A2","B1","C1","D1","D2","E1","F1"]}


if submitted:
    costs = get_costs_from_state()
    result = validate_qiir111(costs)
    st.session_state.last_costs = costs
    st.session_state.last_result = result
    st.session_state.pending_suggestions = result.get("suggestions", {})


# =====================================================
# RISULTATI
# =====================================================
result = st.session_state.last_result
last_costs = st.session_state.last_costs

if not result:
    st.info("Inserisci gli importi e premi **Verifica vincoli**.")
    st.stop()

st.divider()

totale = result.get("totale", 0.0)
ko = [c for c in result["checks"] if not c["passed"]]

k1, k2, k3 = st.columns(3)
k1.metric("Totale progetto", euro_it(totale))
k2.metric("Vincoli KO", str(len(ko)))
k3.metric("Modello", model)

st.subheader("Esito vincoli")

rows = []
for c in result["checks"]:
    rows.append({
        "Esito": "✅ OK" if c["passed"] else "❌ KO",
        "Vincolo": c["title"],
        "Campo": c["field"] or "-",
        "Inserito": euro_it(float(c["current"])) if c["current"] is not None else "-",
        "Limite": euro_it(float(c["limit"])) if c["limit"] is not None else "-",
        "Scostamento": euro_it(float(c["delta"])) if c["delta"] is not None else "-",
        "Suggerimento": euro_it(float(c["suggestion"])) if c["suggestion"] is not None else "-",
        "Nota": c.get("note", "")
    })

df = pd.DataFrame(rows).reset_index(drop=True)
st.dataframe(df, use_container_width=True, hide_index=True)

if len(ko) == 0:
    st.success("✅ Tutti i vincoli risultano rispettati.")
else:
    st.error("❌ Ci sono vincoli NON rispettati (vedi tabella).")


# =====================================================
# AZIONI: suggerimenti + export
# =====================================================
st.subheader("Azioni")

colX, colY = st.columns([1, 1])
suggestions = st.session_state.get("pending_suggestions", {})

with colX:
    if suggestions:
        st.button("✅ Applica suggerimenti", use_container_width=True, on_click=apply_suggestions)
    else:
        st.info("Nessun suggerimento da applicare (vincoli OK oppure non applicabili).")

with colY:
    excel = build_excel(model, last_costs, result)
    st.download_button(
        "⬇️ Scarica report Excel",
        data=excel,
        file_name=f"vincoli_{model}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True
    )


# =====================================================
# MESSAGGIO PRONTO
# =====================================================
st.subheader("Esito Verifica Dati ")

if len(ko) == 0:
    msg = f"""Esito verifica vincoli {model}: ✅ TUTTO OK
Totale progetto: {euro_it(totale)}"""
else:
    msg = f"""Esito verifica vincoli {model}: ❌ VINCOLI NON RISPETTATI
Totale progetto: {euro_it(totale)}

Vincoli KO:
"""
    for c in ko:
        msg += f"- {c['title']}"
        if c.get("field") and c.get("suggestion") is not None:
            msg += f" → Impostare {c['field']} ≤ {euro_it(float(c['suggestion']))}"
        msg += "\n"

st.code(msg)
