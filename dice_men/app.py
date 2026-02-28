import streamlit as st
import random
import time
from pathlib import Path

import base64

def get_base64_image(image_path):
    with open(image_path, "rb") as img_file:
        return base64.b64encode(img_file.read()).decode()

st.set_page_config(layout="wide")

DICE_PATH = Path("dice_images")
ASSETS_PATH = Path("assets")

BASE_BET = 100

# -------------------------
# 🎰 CASINO STYLE CSS
# -------------------------
st.markdown("""
<style>
body {
    background-color: #0b3d2e;
}
.main {
    background-color: #0b3d2e;
}
h1, h2, h3 {
    color: gold;
    text-align: center;
}
.stButton>button {
    background-color: gold;
    color: black;
    font-weight: bold;
    border-radius: 12px;
    width: 200px;
}
.footer-img {
    position: fixed;
    bottom: 0;
    width: 150px;
}
.left-img {
    left: 10px;
}
.right-img {
    right: 10px;
}
</style>
""", unsafe_allow_html=True)

# -------------------------
# SESSION STATE
# -------------------------
if "grand_total" not in st.session_state:
    st.session_state.grand_total = 216

if "player_money" not in st.session_state:
    st.session_state.player_money = 1000

if "master_dice" not in st.session_state:
    st.session_state.master_dice = None

if "round_active" not in st.session_state:
    st.session_state.round_active = False

if "game_over" not in st.session_state:
    st.session_state.game_over = False


# -------------------------
# FUNCTIONS
# -------------------------
def roll_dice():
    return [random.randint(1, 6) for _ in range(3)]

def animate_dice():
    placeholder = st.empty()
    for _ in range(8):
        temp = [random.randint(1, 6) for _ in range(3)]
        cols = placeholder.columns(3)
        for i in range(3):
            cols[i].image(str(DICE_PATH / f"{temp[i]}.png"), width=100)
        time.sleep(0.07)
    placeholder.empty()

def show_dice(dice):
    cols = st.columns(3)
    for i in range(3):
        cols[i].image(str(DICE_PATH / f"{dice[i]}.png"), width=120)

def check_jackpot(dice):
    return dice == [6, 6, 6]

def get_distance(choice, total, master):
    if choice == "Higher" and total > master:
        return total - master
    elif choice == "Lower" and total < master:
        return master - total
    else:
        return -1


# -------------------------
# HEADER DECORATIONS
# -------------------------
top_left, center, top_right = st.columns([1, 3, 1])

with top_left:
    st.image(str(ASSETS_PATH / "joker.png"), width=120)

with center:
    st.title("🎰 DICE MEN 🎲")

with top_right:
    st.image(str(ASSETS_PATH / "coins.png"), width=120)

# -------------------------
# HOW TO PLAY
# -------------------------
with st.expander("📜 How To Play DICE MEN"):
    st.markdown("""
### 🎯 Objective
Start with 1000 coins.  
Each round costs 100 coins × multiplier.

Reduce the Grand Total from 216 to 0.

### 🎲 Round Flow
1. Click **Start Round**
2. Master dice roll
3. Choose:
   - Higher or Lower
   - Multiplier (1x, 2x, 4x, 8x)
4. Click **Play**
5. Player & CPU roll
6. Greater distance from Master wins

### 🏆 Special Rules
- Player rolls 6-6-6 → wins that round
- Master 6-6-6 + Player 6-6-6 → Grand Jackpot (Game ends)
- Same totals → Draw
- Game ends if:
  - Grand Total = 0
  - Money = 0
""")

# -------------------------
# MONEY DISPLAY
# -------------------------
col1, col2 = st.columns([3, 1])
with col2:
    st.markdown(f"## 🎯 Grand Total: {st.session_state.grand_total}")
    st.markdown(f"## 💰 Money: {st.session_state.player_money}")
    st.markdown(f"### 🎲 Base Bet: {BASE_BET}")

st.divider()

# -------------------------
# START ROUND
# -------------------------
if not st.session_state.round_active and not st.session_state.game_over:
    if st.button("🎯 Start Round"):
        animate_dice()
        st.session_state.master_dice = roll_dice()
        st.session_state.round_active = True

# -------------------------
# MASTER SECTION
# -------------------------
if st.session_state.round_active and st.session_state.master_dice:

    st.subheader("🎲 Master Dice")
    show_dice(st.session_state.master_dice)

    master_total = sum(st.session_state.master_dice)
    st.write(f"### Master Total: {master_total}")

    choice = st.radio("Prediction:", ["Higher", "Lower"], horizontal=True)
    multiplier = st.selectbox("Multiplier", [1, 2, 4, 8])

    total_bet = BASE_BET * multiplier
    st.write(f"### Total Bet: {total_bet}")

    if total_bet > st.session_state.player_money:
        st.error("Not enough money!")
    else:
        center_button = st.columns([2,1,2])
        with center_button[1]:
            if st.button("🎲 PLAY"):
                st.session_state.grand_total -= master_total

                st.subheader("🎲 Rolling Player Dice...")
                animate_dice()
                player_dice = roll_dice()
                show_dice(player_dice)
                player_total = sum(player_dice)

                st.subheader("💻 Rolling CPU Dice...")
                animate_dice()
                cpu_dice = roll_dice()
                show_dice(cpu_dice)
                cpu_total = sum(cpu_dice)

                if check_jackpot(st.session_state.master_dice) and check_jackpot(player_dice):
                    st.success("🏆 GRAND JACKPOT!")
                    st.session_state.player_money += total_bet
                    st.session_state.game_over = True
                    st.stop()

                if check_jackpot(player_dice):
                    st.success("🔥 6-6-6! Round Win!")
                    st.session_state.player_money += total_bet
                    st.session_state.round_active = False
                    st.stop()

                if player_total == cpu_total:
                    st.info("🤝 Draw")
                    st.session_state.round_active = False
                    st.stop()

                player_distance = get_distance(choice, player_total, master_total)
                cpu_distance = get_distance(choice, cpu_total, master_total)

                if player_distance > cpu_distance:
                    st.success("✅ You Win!")
                    st.session_state.player_money += total_bet
                else:
                    st.error("❌ CPU Wins!")
                    st.session_state.player_money -= total_bet

                st.session_state.round_active = False

# -------------------------
# GAME END
# -------------------------
if st.session_state.grand_total <= 0:
    st.success("🎉 Grand Total Reached 0!")
    st.session_state.game_over = True

if st.session_state.player_money <= 0:
    st.error("💀 You Ran Out of Money!")
    st.session_state.game_over = True

if st.session_state.game_over:
    if st.button("🔄 Restart Game"):
        st.session_state.grand_total = 216
        st.session_state.player_money = 1000
        st.session_state.master_dice = None
        st.session_state.round_active = False
        st.session_state.game_over = False

# -------------------------
# BOTTOM DECORATIONS
# -------------------------
# -------------------------
# BOTTOM DECORATIONS (FIXED)
# -------------------------

left_img_base64 = get_base64_image(ASSETS_PATH / "left_decor.png")
right_img_base64 = get_base64_image(ASSETS_PATH / "right_decor.png")

st.markdown(
    f"""
    <style>
    .footer-img {{
        position: fixed;
        bottom: 0;
        width: 160px;
        z-index: 1000;
    }}
    .left-img {{
        left: 10px;
    }}
    .right-img {{
        right: 10px;
    }}
    </style>

    <img src="data:image/png;base64,{left_img_base64}" class="footer-img left-img">
    <img src="data:image/png;base64,{right_img_base64}" class="footer-img right-img">
    """,
    unsafe_allow_html=True
)