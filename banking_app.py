import streamlit as st
import json
import os
import hashlib
import uuid
from datetime import datetime
from pathlib import Path

# ─── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="NeoBank",
    page_icon="💳",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─── Persistence ───────────────────────────────────────────────────────────────
DATA_FILE = "bank_data.json"

def load_data():
    if Path(DATA_FILE).exists():
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {"users": {}}

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)

def hash_password(pw):
    return hashlib.sha256(pw.encode()).hexdigest()

# ─── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=Syne:wght@400;600;700;800&display=swap');

*, *::before, *::after { box-sizing: border-box; }

html, body, [data-testid="stAppViewContainer"] {
    background: #0a0a0f !important;
    color: #e8e8f0 !important;
    font-family: 'Syne', sans-serif !important;
}

[data-testid="stAppViewContainer"] > .main {
    background: #0a0a0f !important;
}

[data-testid="stHeader"] { background: transparent !important; }
[data-testid="stSidebar"] { display: none !important; }

/* Hide streamlit branding */
#MainMenu, footer, header { visibility: hidden; }

/* ── Inputs ── */
.stTextInput > div > div > input,
.stNumberInput > div > div > input {
    background: #13131f !important;
    border: 1px solid #2a2a40 !important;
    border-radius: 10px !important;
    color: #e8e8f0 !important;
    font-family: 'Space Mono', monospace !important;
    padding: 12px 16px !important;
    font-size: 14px !important;
    transition: border-color 0.2s !important;
}
.stTextInput > div > div > input:focus,
.stNumberInput > div > div > input:focus {
    border-color: #7c6ffc !important;
    box-shadow: 0 0 0 3px rgba(124, 111, 252, 0.15) !important;
}

.stTextInput label, .stNumberInput label, .stSelectbox label {
    color: #8888aa !important;
    font-family: 'Space Mono', monospace !important;
    font-size: 11px !important;
    text-transform: uppercase !important;
    letter-spacing: 1.5px !important;
    margin-bottom: 6px !important;
}

/* ── Select ── */
.stSelectbox > div > div {
    background: #13131f !important;
    border: 1px solid #2a2a40 !important;
    border-radius: 10px !important;
    color: #e8e8f0 !important;
}

/* ── Buttons ── */
.stButton > button {
    background: linear-gradient(135deg, #7c6ffc, #5b4fe8) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 12px !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important;
    font-size: 14px !important;
    letter-spacing: 0.5px !important;
    padding: 12px 28px !important;
    width: 100% !important;
    transition: all 0.2s !important;
    cursor: pointer !important;
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 24px rgba(124, 111, 252, 0.4) !important;
}
.stButton > button:active {
    transform: translateY(0px) !important;
}

/* ── Alerts ── */
.stSuccess { background: rgba(52, 211, 153, 0.1) !important; border-left: 3px solid #34d399 !important; border-radius: 8px !important; }
.stError   { background: rgba(248, 113, 113, 0.1) !important; border-left: 3px solid #f87171 !important; border-radius: 8px !important; }
.stInfo    { background: rgba(124, 111, 252, 0.1) !important; border-left: 3px solid #7c6ffc !important; border-radius: 8px !important; }
.stWarning { background: rgba(251, 191, 36, 0.1) !important; border-left: 3px solid #fbbf24 !important; border-radius: 8px !important; }

div[data-testid="stAlert"] p { font-family: 'Space Mono', monospace !important; font-size: 13px !important; }

/* Divider */
hr { border-color: #2a2a40 !important; margin: 24px 0 !important; }

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    background: #13131f !important;
    border-radius: 14px !important;
    padding: 6px !important;
    gap: 4px !important;
    border: 1px solid #2a2a40 !important;
}
.stTabs [data-baseweb="tab"] {
    background: transparent !important;
    border-radius: 10px !important;
    color: #8888aa !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 600 !important;
    font-size: 13px !important;
    padding: 10px 20px !important;
    border: none !important;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, #7c6ffc, #5b4fe8) !important;
    color: #fff !important;
}
.stTabs [data-baseweb="tab-highlight"] { display: none !important; }
.stTabs [data-baseweb="tab-border"] { display: none !important; }

/* Metric */
[data-testid="stMetric"] {
    background: #13131f !important;
    border: 1px solid #2a2a40 !important;
    border-radius: 16px !important;
    padding: 20px 24px !important;
}
[data-testid="stMetricLabel"] { color: #8888aa !important; font-family: 'Space Mono', monospace !important; font-size: 11px !important; text-transform: uppercase !important; letter-spacing: 1.5px !important; }
[data-testid="stMetricValue"] { color: #e8e8f0 !important; font-family: 'Space Mono', monospace !important; font-size: 28px !important; font-weight: 700 !important; }
[data-testid="stMetricDelta"] { font-family: 'Space Mono', monospace !important; font-size: 12px !important; }

/* Columns gap */
[data-testid="column"] { padding: 0 8px !important; }
</style>
""", unsafe_allow_html=True)

# ─── HTML Components ────────────────────────────────────────────────────────────

def hero_banner():
    st.markdown("""
    <div style="text-align:center; padding: 48px 0 32px;">
        <div style="font-size:48px; margin-bottom:12px;">💳</div>
        <h1 style="font-family:'Syne',sans-serif; font-size:52px; font-weight:800;
                   background:linear-gradient(135deg,#7c6ffc,#a78bfa,#c4b5fd);
                   -webkit-background-clip:text; -webkit-text-fill-color:transparent;
                   margin:0 0 8px;">NeoBank</h1>
        <p style="font-family:'Space Mono',monospace; font-size:13px; color:#8888aa;
                  letter-spacing:3px; text-transform:uppercase; margin:0;">
            Modern · Secure · Instant
        </p>
    </div>
    """, unsafe_allow_html=True)

def section_header(icon, title, subtitle=""):
    st.markdown(f"""
    <div style="margin-bottom:24px;">
        <div style="display:flex; align-items:center; gap:12px; margin-bottom:4px;">
            <span style="font-size:22px;">{icon}</span>
            <h2 style="font-family:'Syne',sans-serif; font-size:22px; font-weight:800;
                       color:#e8e8f0; margin:0;">{title}</h2>
        </div>
        {'<p style="font-family:Space Mono,monospace;font-size:12px;color:#8888aa;margin:0 0 0 34px;">'+subtitle+'</p>' if subtitle else ''}
    </div>
    """, unsafe_allow_html=True)

def account_card(name, account_id, balance, account_type):
    color_map = {"Savings": "#7c6ffc", "Checking": "#34d399", "Fixed Deposit": "#fbbf24"}
    color = color_map.get(account_type, "#7c6ffc")
    st.markdown(f"""
    <div style="background:linear-gradient(135deg,#13131f,#1a1a2e);
                border:1px solid #2a2a40; border-radius:20px; padding:28px 28px 24px;
                position:relative; overflow:hidden; margin-bottom:16px;">
        <div style="position:absolute;top:-20px;right:-20px;width:120px;height:120px;
                    background:radial-gradient(circle,{color}22,transparent 70%);
                    border-radius:50%;"></div>
        <div style="display:flex; justify-content:space-between; align-items:flex-start;">
            <div>
                <p style="font-family:'Space Mono',monospace;font-size:11px;color:#8888aa;
                           text-transform:uppercase;letter-spacing:2px;margin:0 0 6px;">Account Holder</p>
                <p style="font-family:'Syne',sans-serif;font-size:18px;font-weight:700;
                           color:#e8e8f0;margin:0;">{name}</p>
            </div>
            <span style="background:{color}22;color:{color};padding:6px 14px;
                          border-radius:20px;font-family:Space Mono,monospace;
                          font-size:11px;font-weight:700;border:1px solid {color}44;">
                {account_type}
            </span>
        </div>
        <div style="margin-top:20px;">
            <p style="font-family:'Space Mono',monospace;font-size:11px;color:#8888aa;
                       text-transform:uppercase;letter-spacing:2px;margin:0 0 4px;">Balance</p>
            <p style="font-family:'Space Mono',monospace;font-size:36px;font-weight:700;
                       color:{color};margin:0;">₹{balance:,.2f}</p>
        </div>
        <div style="margin-top:16px;padding-top:16px;border-top:1px solid #2a2a40;">
            <p style="font-family:'Space Mono',monospace;font-size:11px;color:#555570;
                       margin:0;">ACC • {account_id[:8].upper()}</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

def tx_row(tx):
    is_credit = tx["type"] in ("deposit", "transfer_in")
    sign   = "+" if is_credit else "−"
    color  = "#34d399" if is_credit else "#f87171"
    icon   = "↓" if is_credit else "↑"
    label  = tx.get("description", tx["type"].replace("_", " ").title())
    st.markdown(f"""
    <div style="display:flex;justify-content:space-between;align-items:center;
                padding:14px 18px;background:#13131f;border-radius:12px;
                border:1px solid #2a2a40;margin-bottom:8px;">
        <div style="display:flex;align-items:center;gap:14px;">
            <div style="width:36px;height:36px;border-radius:10px;
                        background:{color}1a;border:1px solid {color}33;
                        display:flex;align-items:center;justify-content:center;
                        font-size:16px;color:{color};">{icon}</div>
            <div>
                <p style="font-family:Syne,sans-serif;font-size:14px;font-weight:600;
                           color:#e8e8f0;margin:0;">{label}</p>
                <p style="font-family:Space Mono,monospace;font-size:11px;color:#555570;
                           margin:0;">{tx['timestamp'][:16].replace('T',' ')}</p>
            </div>
        </div>
        <p style="font-family:Space Mono,monospace;font-size:15px;font-weight:700;
                   color:{color};margin:0;">{sign} ₹{tx['amount']:,.2f}</p>
    </div>
    """, unsafe_allow_html=True)

# ─── Session State ─────────────────────────────────────────────────────────────
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "username" not in st.session_state:
    st.session_state.username = None

data = load_data()

# ─── Auth Screen ───────────────────────────────────────────────────────────────
if not st.session_state.logged_in:
    hero_banner()

    _, col, _ = st.columns([1, 1.4, 1])
    with col:
        tab_login, tab_reg = st.tabs(["  Sign In  ", "  Register  "])

        with tab_login:
            st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
            u = st.text_input("Username", key="li_u")
            p = st.text_input("Password", type="password", key="li_p")
            st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
            if st.button("Sign In", key="btn_login"):
                if u in data["users"] and data["users"][u]["password"] == hash_password(p):
                    st.session_state.logged_in = True
                    st.session_state.username  = u
                    st.rerun()
                else:
                    st.error("Invalid credentials.")

        with tab_reg:
            st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
            nu  = st.text_input("Choose Username", key="reg_u")
            nfn = st.text_input("Full Name", key="reg_fn")
            np  = st.text_input("Password", type="password", key="reg_p")
            np2 = st.text_input("Confirm Password", type="password", key="reg_p2")
            acc_type = st.selectbox("Account Type", ["Savings", "Checking", "Fixed Deposit"], key="reg_at")
            st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
            if st.button("Create Account", key="btn_reg"):
                if not all([nu, nfn, np, np2]):
                    st.error("Please fill all fields.")
                elif np != np2:
                    st.error("Passwords do not match.")
                elif nu in data["users"]:
                    st.error("Username already exists.")
                elif len(np) < 4:
                    st.error("Password too short (min 4 chars).")
                else:
                    acc_id = str(uuid.uuid4())
                    data["users"][nu] = {
                        "password":     hash_password(np),
                        "full_name":    nfn,
                        "account_id":   acc_id,
                        "account_type": acc_type,
                        "balance":      0.0,
                        "transactions": [],
                    }
                    save_data(data)
                    st.success(f"Account created! Welcome, {nfn} 🎉")

    st.stop()

# ─── Dashboard ─────────────────────────────────────────────────────────────────
user     = data["users"][st.session_state.username]
username = st.session_state.username

# Top bar
top_l, top_r = st.columns([4, 1])
with top_l:
    st.markdown(f"""
    <div style="padding:20px 0 0;">
        <p style="font-family:Space Mono,monospace;font-size:11px;color:#8888aa;
                   text-transform:uppercase;letter-spacing:2px;margin:0 0 4px;">
            Welcome back</p>
        <h1 style="font-family:Syne,sans-serif;font-size:30px;font-weight:800;
                   color:#e8e8f0;margin:0;">{user['full_name']}</h1>
    </div>
    """, unsafe_allow_html=True)
with top_r:
    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)
    if st.button("Sign Out 🚪"):
        st.session_state.logged_in = False
        st.session_state.username  = None
        st.rerun()

st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

# Account card + metrics
card_col, stat_col = st.columns([1.4, 1])
with card_col:
    account_card(user["full_name"], user["account_id"], user["balance"], user["account_type"])

with stat_col:
    txns = user["transactions"]
    total_in  = sum(t["amount"] for t in txns if t["type"] in ("deposit","transfer_in"))
    total_out = sum(t["amount"] for t in txns if t["type"] in ("withdrawal","transfer_out"))
    st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)
    st.metric("Total Deposited",   f"₹{total_in:,.2f}",   delta=f"{len([t for t in txns if t['type']=='deposit'])} deposits")
    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
    st.metric("Total Withdrawn",   f"₹{total_out:,.2f}",  delta=f"{len([t for t in txns if t['type']=='withdrawal'])} withdrawals")
    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
    st.metric("Total Transactions",str(len(txns)))

st.markdown("<hr>", unsafe_allow_html=True)

# ─── Action Tabs ───────────────────────────────────────────────────────────────
tab_dep, tab_wd, tab_tr, tab_hist, tab_users = st.tabs([
    "  💰 Deposit  ", "  💸 Withdraw  ", "  🔁 Transfer  ",
    "  📋 History  ", "  👥 Accounts  "
])

# ── Deposit ──
with tab_dep:
    st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)
    section_header("💰", "Deposit Funds", "Add money to your account")
    _, form_col, _ = st.columns([1, 2, 1])
    with form_col:
        amount = st.number_input("Amount (₹)", min_value=1.0, step=100.0, key="dep_amt")
        note   = st.text_input("Note (optional)", key="dep_note")
        st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
        if st.button("Deposit Now", key="btn_dep"):
            if amount <= 0:
                st.error("Enter a valid amount.")
            else:
                data["users"][username]["balance"] += amount
                data["users"][username]["transactions"].append({
                    "id":          str(uuid.uuid4())[:8],
                    "type":        "deposit",
                    "amount":      amount,
                    "description": note or "Cash Deposit",
                    "timestamp":   datetime.now().isoformat(),
                })
                save_data(data)
                user = data["users"][username]
                st.success(f"₹{amount:,.2f} deposited successfully! New balance: ₹{user['balance']:,.2f}")
                st.rerun()

# ── Withdraw ──
with tab_wd:
    st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)
    section_header("💸", "Withdraw Funds", "Withdraw money from your account")
    _, form_col, _ = st.columns([1, 2, 1])
    with form_col:
        amount = st.number_input("Amount (₹)", min_value=1.0, step=100.0, key="wd_amt")
        note   = st.text_input("Note (optional)", key="wd_note")
        st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
        if st.button("Withdraw Now", key="btn_wd"):
            if amount <= 0:
                st.error("Enter a valid amount.")
            elif amount > user["balance"]:
                st.error(f"Insufficient funds. Balance: ₹{user['balance']:,.2f}")
            else:
                data["users"][username]["balance"] -= amount
                data["users"][username]["transactions"].append({
                    "id":          str(uuid.uuid4())[:8],
                    "type":        "withdrawal",
                    "amount":      amount,
                    "description": note or "Cash Withdrawal",
                    "timestamp":   datetime.now().isoformat(),
                })
                save_data(data)
                user = data["users"][username]
                st.success(f"₹{amount:,.2f} withdrawn. New balance: ₹{user['balance']:,.2f}")
                st.rerun()

# ── Transfer ──
with tab_tr:
    st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)
    section_header("🔁", "Transfer Funds", "Send money to another account")
    _, form_col, _ = st.columns([1, 2, 1])
    with form_col:
        other_users = [u for u in data["users"] if u != username]
        if not other_users:
            st.info("No other accounts found. Invite someone to join NeoBank!")
        else:
            recipient = st.selectbox("Recipient", other_users, key="tr_rec")
            amount    = st.number_input("Amount (₹)", min_value=1.0, step=100.0, key="tr_amt")
            note      = st.text_input("Message (optional)", key="tr_note")
            st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
            if st.button("Send Money", key="btn_tr"):
                if amount <= 0:
                    st.error("Enter a valid amount.")
                elif amount > user["balance"]:
                    st.error(f"Insufficient funds. Balance: ₹{user['balance']:,.2f}")
                else:
                    rec_name = data["users"][recipient]["full_name"]
                    data["users"][username]["balance"] -= amount
                    data["users"][username]["transactions"].append({
                        "id":          str(uuid.uuid4())[:8],
                        "type":        "transfer_out",
                        "amount":      amount,
                        "description": f"Transfer to {rec_name}" + (f" — {note}" if note else ""),
                        "timestamp":   datetime.now().isoformat(),
                    })
                    data["users"][recipient]["balance"] += amount
                    data["users"][recipient]["transactions"].append({
                        "id":          str(uuid.uuid4())[:8],
                        "type":        "transfer_in",
                        "amount":      amount,
                        "description": f"Transfer from {user['full_name']}" + (f" — {note}" if note else ""),
                        "timestamp":   datetime.now().isoformat(),
                    })
                    save_data(data)
                    user = data["users"][username]
                    st.success(f"₹{amount:,.2f} sent to {rec_name}! Remaining: ₹{user['balance']:,.2f}")
                    st.rerun()

# ── History ──
with tab_hist:
    st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)
    section_header("📋", "Transaction History", f"{len(user['transactions'])} transactions total")
    txns = list(reversed(user["transactions"]))
    if not txns:
        st.info("No transactions yet. Make your first deposit!")
    else:
        filter_col, _ = st.columns([1, 3])
        with filter_col:
            filt = st.selectbox("Filter", ["All", "Deposits", "Withdrawals", "Transfers"], key="hist_filt")
        type_map = {
            "Deposits":    ["deposit"],
            "Withdrawals": ["withdrawal"],
            "Transfers":   ["transfer_in","transfer_out"],
        }
        shown = [t for t in txns if filt == "All" or t["type"] in type_map.get(filt, [])]
        st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
        for t in shown[:30]:
            tx_row(t)
        if len(shown) > 30:
            st.info(f"Showing 30 of {len(shown)} transactions.")

# ── Accounts Directory ──
with tab_users:
    st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)
    section_header("👥", "All Accounts", "NeoBank community")
    cols = st.columns(3)
    color_map = {"Savings": "#7c6ffc", "Checking": "#34d399", "Fixed Deposit": "#fbbf24"}
    for i, (uname, udata) in enumerate(data["users"].items()):
        c = color_map.get(udata["account_type"], "#7c6ffc")
        badge = " 🟢" if uname == username else ""
        cols[i % 3].markdown(f"""
        <div style="background:#13131f;border:1px solid #2a2a40;border-radius:16px;
                    padding:20px;margin-bottom:12px;">
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
                <span style="font-family:Syne,sans-serif;font-size:15px;font-weight:700;
                              color:#e8e8f0;">{udata['full_name']}{badge}</span>
                <span style="background:{c}1a;color:{c};padding:4px 10px;border-radius:20px;
                              font-family:Space Mono,monospace;font-size:10px;
                              border:1px solid {c}33;">{udata['account_type']}</span>
            </div>
            <p style="font-family:Space Mono,monospace;font-size:11px;color:#8888aa;margin:0 0 4px;">
                @{uname}</p>
            <p style="font-family:Space Mono,monospace;font-size:12px;color:#555570;margin:0;">
                {len(udata['transactions'])} transactions</p>
        </div>
        """, unsafe_allow_html=True)
