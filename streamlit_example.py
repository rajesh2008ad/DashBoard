import streamlit as st
from zoneinfo import ZoneInfo, available_timezones
from datetime import datetime
from streamlit_autorefresh import st_autorefresh
import streamlit.components.v1 as components

st.set_page_config(page_title="World Clock", layout="centered")

st.title("🌍 World Clock")
st.write("Pick one or more timezones and see a live clock (digital + analog).")

# Auto-refresh every 1 second
st_autorefresh(interval=1000, key="clock_refresh")

# Build timezone list
tz_list = sorted([tz for tz in available_timezones() if "/" in tz and not tz.startswith("Etc/")])

# Session state to store "pinned" clocks
if "clocks" not in st.session_state:
    st.session_state.clocks = ["America/Chicago"] if "America/Chicago" in tz_list else [tz_list[0]]

# ---- Controls ----
col1, col2 = st.columns([3, 1])

with col1:
    tz_to_add = st.selectbox(
        "Add a city/timezone",
        tz_list,
        index=tz_list.index("America/Chicago") if "America/Chicago" in tz_list else 0,
        key="tz_add_select",
    )

with col2:
    if st.button("➕ Add", use_container_width=True):
        if tz_to_add not in st.session_state.clocks:
            st.session_state.clocks.append(tz_to_add)

if st.button("🗑️ Clear all clocks"):
    st.session_state.clocks = ["America/Chicago"] if "America/Chicago" in tz_list else [tz_list[0]]

st.divider()

def analog_clock_html(h: int, m: int, s: int, size: int = 140) -> str:
    # Convert time to angles (degrees)
    # hour hand moves with minutes/seconds too
    hour_angle = (30 * (h % 12)) + (0.5 * m) + (0.5 / 60) * s
    min_angle  = (6 * m) + (0.1 * s)
    sec_angle  = 6 * s

    # Simple CSS clock face + hands
    return f"""
    <div style="
        width:{size}px; height:{size}px; border:6px solid rgba(120,120,120,0.35);
        border-radius:50%; position:relative; background:rgba(255,255,255,0.03);
        box-shadow: inset 0 0 0 2px rgba(255,255,255,0.06);
        ">
        <!-- tick marks (12, 3, 6, 9) -->
        <div style="position:absolute; left:50%; top:8px; transform:translateX(-50%); width:6px; height:12px; background:rgba(120,120,120,0.55); border-radius:3px;"></div>
        <div style="position:absolute; right:8px; top:50%; transform:translateY(-50%); width:12px; height:6px; background:rgba(120,120,120,0.55); border-radius:3px;"></div>
        <div style="position:absolute; left:50%; bottom:8px; transform:translateX(-50%); width:6px; height:12px; background:rgba(120,120,120,0.55); border-radius:3px;"></div>
        <div style="position:absolute; left:8px; top:50%; transform:translateY(-50%); width:12px; height:6px; background:rgba(120,120,120,0.55); border-radius:3px;"></div>

        <!-- hour hand -->
        <div style="
            position:absolute; left:50%; top:50%;
            width:{int(size*0.28)}px; height:6px;
            background:rgba(80,80,80,0.9);
            transform-origin:0% 50%;
            transform:translateY(-50%) rotate({hour_angle}deg);
            border-radius:6px;
        "></div>

        <!-- minute hand -->
        <div style="
            position:absolute; left:50%; top:50%;
            width:{int(size*0.38)}px; height:4px;
            background:rgba(80,80,80,0.75);
            transform-origin:0% 50%;
            transform:translateY(-50%) rotate({min_angle}deg);
            border-radius:6px;
        "></div>

        <!-- second hand -->
        <div style="
            position:absolute; left:50%; top:50%;
            width:{int(size*0.42)}px; height:2px;
            background:rgba(200,60,60,0.9);
            transform-origin:0% 50%;
            transform:translateY(-50%) rotate({sec_angle}deg);
            border-radius:6px;
        "></div>

        <!-- center dot -->
        <div style="
            position:absolute; left:50%; top:50%;
            width:10px; height:10px; background:rgba(80,80,80,0.9);
            border:2px solid rgba(255,255,255,0.6);
            transform:translate(-50%,-50%); border-radius:50%;
        "></div>
    </div>
    """

# ---- Display clocks (live) ----
for tz_name in st.session_state.clocks:
    tz = ZoneInfo(tz_name)
    now_local = datetime.now(tz)

    with st.container(border=True):
        top = st.columns([4, 1])
        top[0].markdown(f"### {tz_name.split('/')[-1].replace('_',' ')}")
        if top[1].button("❌", key=f"remove_{tz_name}"):
            st.session_state.clocks = [x for x in st.session_state.clocks if x != tz_name]
            st.rerun()

        # Digital + Analog side-by-side
        left, right = st.columns([2.2, 1])

        with left:
            st.markdown(
                f"""
                <div style="font-size:42px; font-weight:700; line-height:1.1;">
                    {now_local.strftime("%I:%M:%S %p")}
                </div>
                <div style="font-size:16px; opacity:0.8;">
                    {now_local.strftime("%A, %Y-%m-%d")}
                </div>
                """,
                unsafe_allow_html=True,
            )

        with right:
            components.html(
    analog_clock_html(
        now_local.hour,
        now_local.minute,
        now_local.second,
        size=140
    ),
    height=160,
)

st.caption("Install: pip install streamlit-autorefresh")