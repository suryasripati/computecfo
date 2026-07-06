import streamlit as st

# Set Page Config to wide layout
st.set_page_config(page_title="Compute Costs Budgeting Framework", layout="wide")

# ==========================================
# CUSTOM CSS FOR STICKY HEADER & SEPARATE SCROLLING
# ==========================================
st.markdown("""
    <style>
        /* Reduce spacing around main block */
        .block-container {
            padding-top: 1.5rem !important;
            padding-bottom: 1rem !important;
        }
        
        /* Make Left Column Independent Scrollable & Lock Header */
        div[data-testid="stColumn"]:nth-of-type(1) {
            max-height: 80vh;
            overflow-y: auto;
            padding-right: 15px;
        }
        
        /* Keep Right Column Frozen in View */
        div[data-testid="stColumn"]:nth-of-type(2) {
            position: sticky;
            top: 2rem;
            max-height: 85vh;
        }
        
        /* Custom font scaling for clean headers */
        .custom-section-header {
            font-size: 24px !important;
            font-weight: 600 !important;
            margin-bottom: 15px !important;
            white-space: nowrap;
        }
        .custom-sub-header {
            font-size: 18px !important;
            font-weight: 500 !important;
            margin-top: 10px !important;
            margin-bottom: 10px !important;
        }
    </style>
""", unsafe_transform=True)

# 2. Main Locked Header Title (Sub-caption deleted, spacing reduced)
st.title("📊 Framework for Compute Costs Budgeting & Monitoring")

# Create Main Columns to divide inputs and dashboard cleanly
main_left, main_right = st.columns([1.1, 2], gap="large")

# ==========================================
# LEFT SIDE: INPUTS FOR BUDGETING
# ==========================================
with main_left:
    # 3. Reduced font size matching right side
    st.markdown('<p class="custom-section-header">📋 Inputs for Budgeting</p>', unsafe_transform=True)
    
    with st.expander("🏢 1. Firmographics & Strategy Context", expanded=True):
        revenue = st.slider("Annual Revenue ($M)", 10, 500, 50, step=5)
        role = st.selectbox("Your Executive Role", ["CFO / Finance VP", "CTO / Engineering VP", "CIO / IT Director", "CEO / Founder"])
        biz_mix = st.slider("Business Mix (% SaaS vs. Tech Services)", 0, 100, 50, help="0% = Pure Services, 100% = Pure SaaS")
        growth = st.selectbox("Growth Outlook (YoY Target)", ["Stable (0-10%)", "Moderate (10-30%)", "High Growth (>30%)"], index=1)

    with st.expander("⚙️ 2. Customizable Unit Cost Benchmarks", expanded=False):
        u_saas_user = st.number_input("Standard SaaS User Cost ($/mo)", value=2.00, step=0.50)
        u_dedicated = st.number_input("Single-Tenant Env Cost ($/mo)", value=1500.00, step=100.00)
        u_eng = st.number_input("Eng Sandbox Cost ($/engineer/mo)", value=150.00, step=25.00)
        u_poc = st.number_input("Active PoC/Pilot Cost ($/mo)", value=300.00, step=50.00)

    with st.expander("⚡ 3. Operational Delivery Volumes", expanded=True):
        saas_users = st.sidebar.number_input("Active Multi-Tenant Users", value=15000, step=1000, key="saas_u")
        dedicated_clients = st.sidebar.number_input("Dedicated Single-Tenant Clients", value=15, step=1, key="ded_c")
        concurrent_pocs = st.sidebar.number_input("Concurrent Client PoCs / Pilots", value=4, step=1, key="pocs")
        engineers = st.sidebar.number_input("R&D / Delivery Engineers", value=60, step=5, key="engs")
        
        data_intensity = st.selectbox("Platform Data Profile", ["Low (1.0x)", "Medium (1.3x)", "High (1.8x)"], index=1)
        hygiene = st.selectbox("Environment Hygiene Discipline", ["High (Auto-shutdown)", "Medium (Manual cleanups)", "Low (Always-on 24/7)"], index=1)

    with st.expander("🤖 4. Advanced AI Tech Footprint", expanded=True):
        ai_adoption = st.slider("AI Feature Adoption Rate (%)", 0, 100, 20)
        ai_profile = st.selectbox("AI Token Workload Intensity", ["Light (100K tokens/mo)", "Medium (500K tokens/mo)", "Heavy (2.5M tokens/mo)"], index=1)
        
    with st.expander("💳 5. Procurement & FinOps Strategy", expanded=True):
        ri_coverage = st.slider("Cloud Commitment (RI / Savings Plans) Coverage %", 0, 100, 40)

# ==========================================
# DYNAMIC MATH LOGIC ENGINE
# ==========================================
growth_buffers = {"Stable (0-10%)": 1.0, "Moderate (10-30%)": 1.10, "High Growth (>30%)": 1.25}
buffer = growth_buffers[growth]

data_mults = {"Low (1.0x)": 1.0, "Medium (1.3x)": 1.3, "High (1.8x)": 1.8}
data_mult = data_mults[data_intensity]

ai_costs = {"Light (100K tokens/mo)": 1.50, "Medium (500K tokens/mo)": 7.50, "Heavy (2.5M tokens/mo)": 37.50}
ai_cost_per_user = ai_costs[ai_profile]

hygiene_waste_pcts = {"High (Auto-shutdown)": 0.05, "Medium (Manual cleanups)": 0.25, "Low (Always-on 24/7)": 0.45}
current_waste_factor = hygiene_waste_pcts[hygiene]

# Calculations
raw_saas_cogs = (saas_users * u_saas_user * 12) * data_mult
raw_dedicated_cogs = (dedicated_clients * u_dedicated * 12) * data_mult
ai_inference_cogs = (saas_users * (ai_adoption / 100.0) * ai_cost_per_user * 12)
total_raw_cogs = raw_saas_cogs + raw_dedicated_cogs + ai_inference_cogs

discounted_cogs = total_raw_cogs * (ri_coverage / 100.0) * 0.70
on_demand_cogs = total_raw_cogs * (1.0 - (ri_coverage / 100.0))
total_cogs_compute = (discounted_cogs + on_demand_cogs) * buffer

base_internal_opex = (engineers * u_eng * 12) + (concurrent_pocs * u_poc * 12)
total_opex_compute = base_internal_opex * (1.0 + current_waste_factor) * buffer

total_compute_spend = total_cogs_compute + total_opex_compute
compute_pct_revenue = (total_compute_spend / (revenue * 1000000.0)) * 100.0

cogs_missed_savings = total_raw_cogs * (1.0 - (ri_coverage / 100.0)) * 0.30 * 0.50 
opex_hygiene_waste = base_internal_opex * (current_waste_factor - 0.05) * buffer 
dynamic_recoverable_ebitda = max(0.0, cogs_missed_savings + opex_hygiene_waste)

blended_users = saas_users + (dedicated_clients * 50) 
unit_cost_to_serve = total_cogs_compute / max(1, blended_users)
ai_margin_drag_pct = (ai_inference_cogs / max(1.0, total_cogs_compute)) * 100.0
uncommitted_risk_capital = on_demand_cogs * buffer

# ==========================================
# RIGHT SIDE: COMPUTE COSTS DASHBOARD (FROZEN/STICKY VIEW)
# ==========================================
with main_right:
    # 3. Matched Section Header Size
    st.markdown('<p class="custom-section-header">💻 Compute Costs Dashboard</p>', unsafe_transform=True)
    
    # Row 1: Top-Line summary tiles
    kpi1, kpi2, kpi3 = st.columns(3)
    kpi1.metric("Total Budget Footprint", f"${total_compute_spend:,.0f}")
    kpi2.metric("Compute % of Revenue", f"{compute_pct_revenue:.2f}%")
    kpi3.metric("Recoverable EBITDA Leakage", f"${dynamic_recoverable_ebitda:,.0f}")
    
    st.markdown("---")
    
    dash_cfo, dash_cto = st.columns(2)
    
    with dash_cfo:
        # 5. Changed title text and compressed font sizing
        st.markdown('<p class="custom-sub-header">🏦 CFO Suite</p>', unsafe_transform=True)
        
        cfo1, cfo2 = st.columns(2)
        cfo1.metric("Production COGS", f"${total_cogs_compute:,.0f}")
        cfo2.metric("Internal OpEx", f"${total_opex_compute:,.0f}")
        
        st.metric("On-Demand Pricing Risk", f"${uncommitted_risk_capital:,.0f}")
        
        recommended_gm = 45.0 + (biz_mix / 100.0) * 35.0
        st.write(f"📈 *SaaS Base Production:* `${base_saas_cogs * buffer:,.0f}`")
        st.write(f"🏢 *Dedicated Environment Tiers:* `${base_dedicated_cogs * buffer:,.0f}`")
        st.caption(f"💡 *Target Gross Margin Floor:* **{recommended_gm:.1f}%**")

    with dash_cto:
        # 5. Changed title text and compressed font sizing
        st.markdown('<p class="custom-sub-header">⚙️ CTO Suite</p>', unsafe_transform=True)
        
        cto1, cto2 = st.columns(2)
        cto1.metric("Unit Cost-to-Serve", f"${unit_cost_to_serve:.2f}")
        cto2.metric("Advanced Tech AI Cost", f"${ai_inference_cogs:,.0f}")
        
        st.metric("AI Share of Direct COGS", f"{ai_margin_drag_pct:.1f}%")
        
        st.write(f"📦 *Scale Headroom Buffer:* `+{int((buffer-1)*100)}%` reserve scale")
        st.write(f"🏷️ *Pricing Commitment Efficiency:* `{ri_coverage}%` on RIs")

    # Dynamic Strategy Advisory Box
    st.markdown("---")
    st.markdown(f"**🎯 Strategic Advisory Insight (Tailored for {role})**")
    if "CFO" in role:
        st.caption(f"Priority: Move aggressively to shift the uncommitted `${uncommitted_risk_capital:,.0f}` into structured hybrid commitment instruments to permanently secure gross margins.")
    elif "CTO" in role or "CIO" in role:
        st.caption(f"Priority: Tackle non-production environments immediately. Current configurations suffer a `{current_waste_factor*100:.0f}%` runtime waste penalty.")
    else:
        st.caption(f"Priority: Your infrastructure footprint uses `{compute_pct_revenue:.2f}%` of revenue. Ensure enterprise contract rates explicitly outpace your current `${unit_cost_to_serve:.2f}` cost-to-serve index.")
