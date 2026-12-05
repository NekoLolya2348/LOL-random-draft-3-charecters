import streamlit as st
import random
from io import BytesIO

st.set_page_config(page_title="LoL Drafter", page_icon="🎮", layout="wide")

ROLES = ["Топ", "Лес", "Мид", "Адк", "Поддержка"]
DDRAGON_VERSION = "15.10.1"

CHAMPIONS_BY_ROLE = {
    "Топ": ["Ёнэ", "Акали", "Амбесса", "Атрокс", "Варвик", "Вейн", "Волибир", "Гангпланк", "Гарен", "Гвен", "Гнар", "Грагас", "Дариус", "Джакс", "Джейс", "Доктор Мундо", "Иллаой", "Ирелия", "Йорик", "К'Санте", "Камилла", "Квинн", "Кейл", "Кеннен", "Клед", "Мальфит", "Мордекайзер", "Насус", "Олаф", "Орн", "Пантеон", "Поппи", "Райз", "Рамбл", "Ренектон", "Ривен", "Сетт", "Синджед", "Сион", "Таам Кенч", "Тимо", "Трандл", "Триндамир", "Удир", "Ургот", "Фиора", "Хеймердингер", "Чо'Гат", "Шен", "Ясуо"],
    "Лес": ["Амуму", "Бел'Вет", "Брайер", "Вай", "Варвик", "Виего", "Волибир", "Вуконг", "Гвен", "Гекарим", "Грагас", "Грейвз", "Джарван IV", "Джейс", "Диана", "Доктор Мундо", "Зайра", "Зак", "Зед", "Иверн", "Ка'Зикс", "Каин", "Картус", "Квинн", "Киана", "Киндред", "Ксин Жао", "Ли Син", "Лиллия", "Мастер Йи", "Наафири", "Нидали", "Ноктюрн", "Нуну и Виллумп", "Раммус", "Рек'Сай", "Ренгар", "Сайлас", "Седжуани", "Скарнер", "Талия", "Талон", "Трандл", "Удир", "Фиддлстикс", "Чо'Гат", "Шако", "Шивана", "Эвелинн", "Экко", "Элиза"],
    "Мид": ["Ёнэ", "Аврора", "Азир", "Акали", "Акшан", "Анивия", "Ари", "Аурелион Сол", "Вейгар", "Векс", "Вел'Коз", "Виктор", "Владимир", "Галио", "Диана", "Зед", "Зерат", "Зиггс", "Зои", "Ирелия", "Кассадин", "Кассиопея", "Катарина", "Киана", "Ле Блан", "Лиссандра", "Локк", "Люкс", "Мальзахар", "Мэл", "Орианна", "Райз", "Сайлас", "Синдра", "Талия", "Талон", "Твистед Фэйт", "Физз", "Хвэй", "Эзреаль", "Экко", "Энни", "Ясуо"],
    "Адк": ["Аурелион Сол", "Афелий", "Варус", "Вейн", "Джин", "Джинкс", "Дрейвен", "Зери", "Зиггс", "Кай'Са", "Калиста", "Картус", "Кейтлин", "Ког'Мао", "Корки", "Люциан", "Мисс Фортуна", "Мэл", "Нила", "Самира", "Сивир", "Смолдер", "Твич", "Тристана", "Шая", "Эзреаль", "Эш", "Юнара"],
    "Поддержка": ["Алистар", "Бард", "Блицкранк", "Браум", "Брэнд", "Вел'Коз", "Галио", "Жанна", "Зайра", "Зерат", "Зилеан", "Зои", "Камилла", "Карма", "Леона", "Лулу", "Люкс", "Маокай", "Милио", "Моргана", "Нами", "Наутилус", "Нико", "Пайк", "Пантеон", "Поппи", "Релл", "Рената Гласк", "Рэйкан", "Свейн", "Сенна", "Серафина", "Сона", "Сорака", "Таам Кенч", "Тарик", "Треш", "Юми"],
}

RU_TO_EN = {
    "Ёнэ": "Yone", "Аврора": "Aurora", "Азир": "Azir", "Акали": "Akali", "Акшан": "Akshan", "Алистар": "Alistar", "Амбесса": "Ambessa", "Амуму": "Amumu", "Анивия": "Anivia", "Ари": "Ahri", "Атрокс": "Aatrox", "Аурелион Сол": "AurelionSol", "Афелий": "Aphelios", "Бард": "Bard", "Бел'Вет": "Belveth", "Блицкранк": "Blitzcrank", "Брайер": "Briar", "Браум": "Braum", "Брэнд": "Brand", "Вай": "Vi", "Варвик": "Warwick", "Варус": "Varus", "Вейгар": "Veigar", "Вейн": "Vayne", "Векс": "Vex", "Вел'Коз": "Velkoz", "Виего": "Viego", "Виктор": "Viktor", "Владимир": "Vladimir", "Волибир": "Volibear", "Вуконг": "MonkeyKing", "Галио": "Galio", "Гангпланк": "Gangplank", "Гарен": "Garen", "Гвен": "Gwen", "Гекарим": "Hecarim", "Гнар": "Gnar", "Грагас": "Gragas", "Грейвз": "Graves", "Дариус": "Darius", "Джакс": "Jax", "Джарван IV": "JarvanIV", "Джейс": "Jayce", "Джин": "Jhin", "Джинкс": "Jinx", "Диана": "Diana", "Доктор Мундо": "DrMundo", "Дрейвен": "Draven", "Жанна": "Janna", "Зайра": "Zyra", "Зак": "Zac", "Зед": "Zed", "Зерат": "Xerath", "Зери": "Zeri", "Зиггс": "Ziggs", "Зилеан": "Zilean", "Зои": "Zoe", "Иверн": "Ivern", "Иллаой": "Illaoi", "Ирелия": "Irelia", "Йорик": "Yorick", "К'Санте": "KSante", "Ка'Зикс": "Khazix", "Каин": "Kayn", "Кай'Са": "Kaisa", "Калиста": "Kalista", "Камилла": "Camille", "Карма": "Karma", "Картус": "Karthus", "Кассадин": "Kassadin", "Кассиопея": "Cassiopeia", "Катарина": "Katarina", "Квинн": "Quinn", "Кейл": "Kayle", "Кейтлин": "Caitlyn", "Кеннен": "Kennen", "Киана": "Qiyana", "Киндред": "Kindred", "Клед": "Kled", "Ког'Мао": "KogMaw", "Корки": "Corki", "Ксин Жао": "XinZhao", "Ле Блан": "Leblanc", "Леона": "Leona", "Ли Син": "LeeSin", "Лиллия": "Lillia", "Лиссандра": "Lissandra", "Локк": "Locke", "Лулу": "Lulu", "Люкс": "Lux", "Люциан": "Lucian", "Мальзахар": "Malzahar", "Мальфит": "Malphite", "Маокай": "Maokai", "Мастер Йи": "MasterYi", "Милио": "Milio", "Мисс Фортуна": "MissFortune", "Моргана": "Morgana", "Мордекайзер": "Mordekaiser", "Мэл": "Mel", "Наафири": "Naafiri", "Нами": "Nami", "Насус": "Nasus", "Наутилус": "Nautilus", "Нидали": "Nidalee", "Нико": "Neeko", "Нила": "Nilah", "Ноктюрн": "Nocturne", "Нуну и Виллумп": "Nunu", "Олаф": "Olaf", "Орианна": "Orianna", "Орн": "Ornn", "Пайк": "Pyke", "Пантеон": "Pantheon", "Поппи": "Poppy", "Райз": "Ryze", "Рамбл": "Rumble", "Раммус": "Rammus", "Рек'Сай": "RekSai", "Релл": "Rell", "Рената Гласк": "Renata", "Ренгар": "Rengar", "Ренектон": "Renekton", "Ривен": "Riven", "Рэйкан": "Rakan", "Сайлас": "Sylas", "Самира": "Samira", "Свейн": "Swain", "Седжуани": "Sejuani", "Сенна": "Senna", "Серафина": "Seraphine", "Сетт": "Sett", "Сивир": "Sivir", "Синджед": "Singed", "Синдра": "Syndra", "Сион": "Sion", "Скарнер": "Skarner", "Смолдер": "Smolder", "Сона": "Sona", "Сорака": "Soraka", "Таам Кенч": "TahmKench", "Талия": "Taliyah", "Талон": "Talon", "Тарик": "Taric", "Твистед Фэйт": "TwistedFate", "Твич": "Twitch", "Тимо": "Teemo", "Трандл": "Trundle", "Треш": "Thresh", "Триндамир": "Tryndamere", "Тристана": "Tristana", "Удир": "Udyr", "Ургот": "Urgot", "Фиддлстикс": "Fiddlesticks", "Физз": "Fizz", "Фиора": "Fiora", "Хвэй": "Hwei", "Хеймердингер": "Heimerdinger", "Чо'Гат": "Chogath", "Шако": "Shaco", "Шая": "Xayah", "Шен": "Shen", "Шивана": "Shyvana", "Эвелинн": "Evelynn", "Эзреаль": "Ezreal", "Экко": "Ekko", "Элиза": "Elise", "Энни": "Annie", "Эш": "Ashe", "Юми": "Yuumi", "Юнара": "Yunara", "Ясуо": "Yasuo",
}


def _api_name(ru: str) -> str:
    api = RU_TO_EN.get(ru, ru).replace(" ", "").replace("'", "").replace(".", "")
    return "MonkeyKing" if api == "Wukong" else api


@st.cache_data(show_spinner=False, ttl=86400)
def get_champ_image(ru: str, banned: bool) -> bytes:
    import requests
    from PIL import Image, ImageDraw
    url = f"https://ddragon.leagueoflegends.com/cdn/{DDRAGON_VERSION}/img/champion/{_api_name(ru)}.png"
    try:
        r = requests.get(url, timeout=10)
        r.raise_for_status()
        img = Image.open(BytesIO(r.content)).convert("RGBA").resize((96, 96), Image.LANCZOS)
    except Exception:
        img = Image.new("RGBA", (96, 96), (80, 80, 80, 255))
    if banned:
        img = Image.alpha_composite(img, Image.new("RGBA", (96, 96), (0, 0, 0, 130)))
        draw = ImageDraw.Draw(img)
        draw.line([(8, 8), (88, 88)], fill=(255, 40, 40, 255), width=8)
        draw.line([(8, 88), (88, 8)], fill=(255, 40, 40, 255), width=8)
    buf = BytesIO()
    img.save(buf, "PNG")
    return buf.getvalue()


# ================= SESSION STATE =================
def init_state():
    defaults = {
        "phase": "setup",
        "team_a": [None] * 5,
        "team_b": [None] * 5,
        "available_players": [],
        "draft_sequence": [],
        "turn_idx": 0,
        "roles_data": {"A": [], "B": []},
        "banned": set(),
        "used_champions": set(),
        "rolled_history": set(),
        "last_fallback": False,
        "pending_change": None,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


init_state()


def reset_all():
    for k in list(st.session_state.keys()):
        del st.session_state[k]
    init_state()


# ================= CORE LOGIC =================
def change_role(team_key, from_idx, new_role):
    to_idx = ROLES.index(new_role)
    if to_idx == from_idx:
        return
    team = st.session_state.team_a if team_key == "A" else st.session_state.team_b
    team[from_idx], team[to_idx] = team[to_idx], team[from_idx]
    rd = st.session_state.roles_data[team_key]
    if rd and from_idx < len(rd) and to_idx < len(rd):
        rd[from_idx]["player"], rd[to_idx]["player"] = rd[to_idx]["player"], rd[from_idx]["player"]


def toggle_ban(champ):
    if champ in st.session_state.banned:
        st.session_state.banned.remove(champ)
    else:
        st.session_state.banned.add(champ)


def start_draft(players, cap1, cap2):
    dtype = st.session_state.draft_type
    if dtype == "random":
        random.shuffle(players)
        st.session_state.team_a = list(players[:5])
        st.session_state.team_b = list(players[5:10])
        st.session_state.available_players = []
        st.session_state.phase = "results"
        finish_draft()
        return

    if cap1 == cap2:
        st.error("Капитаны должны различаться")
        return

    available = [p for p in players if p not in (cap1, cap2)]
    st.session_state.team_a = [cap1, None, None, None, None]
    st.session_state.team_b = [cap2, None, None, None, None]
    st.session_state.available_players = available
    st.session_state.draft_sequence = (
        ["A", "B", "B", "A", "A", "B", "B", "A"] if dtype == "snake"
        else ["A", "B", "A", "B", "A", "B", "A", "B"]
    )
    st.session_state.turn_idx = 0
    st.session_state.phase = "drafting"


def make_pick(player):
    team_key = st.session_state.draft_sequence[st.session_state.turn_idx]
    team = st.session_state.team_a if team_key == "A" else st.session_state.team_b
    for i in range(5):
        if team[i] is None:
            team[i] = player
            break
    st.session_state.available_players.remove(player)
    st.session_state.turn_idx += 1
    if st.session_state.turn_idx >= len(st.session_state.draft_sequence):
        finish_draft()


def finish_draft():
    st.session_state.phase = "results"
    if st.session_state.mode == "random_3":
        assign_champs(reroll_roles=False)


def assign_champs(reroll_roles=False):
    team_a = list(st.session_state.team_a)
    team_b = list(st.session_state.team_b)
    if reroll_roles:
        random.shuffle(team_a)
        random.shuffle(team_b)
        st.session_state.team_a = team_a
        st.session_state.team_b = team_b

    st.session_state.used_champions = set()
    st.session_state.banned = set()
    st.session_state.roles_data = {"A": [], "B": []}

    fallback = False
    for team_key, team in (("A", team_a), ("B", team_b)):
        for i, player in enumerate(team):
            role = ROLES[i]
            avail = [c for c in CHAMPIONS_BY_ROLE[role]
                     if c not in st.session_state.used_champions
                     and c not in st.session_state.rolled_history]
            if len(avail) < 3:
                avail = [c for c in CHAMPIONS_BY_ROLE[role]
                         if c not in st.session_state.used_champions]
                fallback = True
                if len(avail) < 3:
                    avail = list(CHAMPIONS_BY_ROLE[role])
            random.shuffle(avail)
            champs = avail[:3]
            for c in champs:
                st.session_state.used_champions.add(c)
                st.session_state.rolled_history.add(c)
            st.session_state.roles_data[team_key].append(
                {"player": player, "role": role, "champs": champs}
            )
    st.session_state.last_fallback = fallback


# ================= UI =================
def render_slot(team_key, idx, show_champs=False):
    team = st.session_state.team_a if team_key == "A" else st.session_state.team_b
    player = team[idx] if idx < len(team) else None
    rd = st.session_state.roles_data[team_key]

    with st.container(border=True):
        col_role, col_name = st.columns([1, 2])
        with col_role:
            if st.button(f"🎭 {ROLES[idx]}", key=f"rb_{team_key}_{idx}", use_container_width=True):
                st.session_state.pending_change = (team_key, idx)
                st.rerun()
        with col_name:
            st.markdown(f"**{player if player else ':gray[—]'}**")

        if show_champs and rd and idx < len(rd):
            cols = st.columns(3)
            for j, champ in enumerate(rd[idx]["champs"]):
                with cols[j]:
                    banned = champ in st.session_state.banned
                    st.image(get_champ_image(champ, banned), width=96)
                    if st.button("↩️" if banned else "🚫",
                                 key=f"ban_{team_key}_{idx}_{j}",
                                 use_container_width=True):
                        toggle_ban(champ)
                        st.rerun()
                    st.caption(champ)


def render_role_picker():
    pending = st.session_state.get("pending_change")
    if not pending:
        return
    tk, idx = pending
    st.warning(f"Выбери новую роль для слота {idx + 1} ({ROLES[idx]})")
    cols = st.columns(6)
    for j, role in enumerate(ROLES):
        if cols[j].button(role, key=f"roleopt_{tk}_{idx}_{j}", use_container_width=True):
            change_role(tk, idx, role)
            st.session_state.pending_change = None
            st.rerun()
    if cols[5].button("✖ Отмена", key=f"cancel_{tk}_{idx}", use_container_width=True):
        st.session_state.pending_change = None
        st.rerun()


# ================= SIDEBAR =================
with st.sidebar:
    st.title("⚙️ Настройки")
    st.session_state.mode = st.radio(
        "Режим игры", ["classic", "random_3"],
        format_func=lambda x: "Классика (только команды)" if x == "classic" else "Рандом 3 героев",
    )
    st.session_state.draft_type = st.radio(
        "Тип драфта", ["snake", "one_by_one", "random"],
        format_func=lambda x: {"snake": "Змейка (1-2-2-2-2-1)",
                               "one_by_one": "По одному",
                               "random": "Случайно (без капитанов)"}[x],
    )
    st.caption(f"📜 История рероллов: {len(st.session_state.rolled_history)} героев")

    if st.session_state.phase == "results" and st.session_state.mode == "random_3":
        if st.button("🎲 Реролл ролей и героев", use_container_width=True):
            assign_champs(reroll_roles=True)
            st.rerun()
        if st.button("🔄 Реролл только героев", use_container_width=True):
            assign_champs(reroll_roles=False)
            st.rerun()

    if st.button("❌ Сброс", use_container_width=True):
        reset_all()
        st.rerun()


# ================= MAIN =================
if st.session_state.phase == "setup":
    st.header("🚀 Настройка драфта")
    st.caption("⚠️ В браузере OCR скриншота недоступен — вставь ники руками (по одному в строке).")
    players_text = st.text_area(
        "Игроки (ровно 10):", height=250,
        placeholder="Игрок 1\nИгрок 2\n...",
    )
    players = [p.strip() for p in players_text.split("\n") if p.strip()]
    st.caption(f"Найдено игроков: **{len(players)}/10**")

    if len(players) == 10 and st.session_state.draft_type != "random":
        random_caps = st.checkbox("Выбрать капитанов случайно")
        if random_caps:
            shuffled = players.copy()
            random.shuffle(shuffled)
            cap1, cap2 = shuffled[0], shuffled[1]
            st.info(f"🔵 {cap1}  vs  🔴 {cap2}")
        else:
            c1, c2 = st.columns(2)
            with c1:
                cap1 = st.selectbox("Капитан 1 (Синие)", players, index=0, key="cap1")
            with c2:
                cap2 = st.selectbox("Капитан 2 (Красные)", players, index=1, key="cap2")
    else:
        cap1 = cap2 = None

    if len(players) == 10 and st.button("🚀 НАЧАТЬ ДРАФТ", type="primary", use_container_width=True):
        start_draft(players, cap1, cap2)
        st.rerun()


elif st.session_state.phase == "drafting":
    render_role_picker()
    turn = st.session_state.draft_sequence[st.session_state.turn_idx]
    team_name = "🔵 Team 1 (Синие)" if turn == "A" else "🔴 Team 2 (Красные)"
    st.subheader(f"Ход команды {team_name}")

    col_a, col_pool, col_b = st.columns([2, 1.5, 2])
    with col_a:
        st.markdown("### 🔵 Team 1")
        for i in range(5):
            render_slot("A", i)
    with col_pool:
        st.markdown("### ⏳ Пул игроков")
        for p in st.session_state.available_players:
            if st.button(p, key=f"pick_{p}", use_container_width=True):
                make_pick(p)
                st.rerun()
    with col_b:
        st.markdown("### 🔴 Team 2")
        for i in range(5):
            render_slot("B", i)


elif st.session_state.phase == "results":
    render_role_picker()

    if st.session_state.mode == "random_3":
        if st.session_state.last_fallback:
            st.warning("⚠️ Пул истории почти исчерпан — возможны повторы из истории")
        else:
            st.success("🎲 Герои распределены! Клик по 🚫 — забанить/разбанить чемпиона.")
    else:
        st.success("✅ Драфт классики завершён. Команды сформированы.")

    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("### 🔵 Team 1")
        for i in range(5):
            render_slot("A", i, show_champs=(st.session_state.mode == "random_3"))
    with col_b:
        st.markdown("### 🔴 Team 2")
        for i in range(5):
            render_slot("B", i, show_champs=(st.session_state.mode == "random_3"))