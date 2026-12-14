import json
import random
import uuid
from io import BytesIO
from pathlib import Path
from typing import Dict, Set

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, HTMLResponse, Response
from PIL import Image

app = FastAPI()

ROLES = ["Топ", "Лес", "Мид", "Адк", "Поддержка"]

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

CHAMP_IMAGES_DIR = Path(__file__).parent / "champ_images"

_buf = BytesIO()
Image.new("RGBA", (96, 96), (80, 80, 80, 255)).save(_buf, "PNG")
PLACEHOLDER_PNG = _buf.getvalue()


class Room:
    def __init__(self, room_id: str):
        self.room_id = room_id
        self.admin_token = uuid.uuid4().hex
        self.clients: Set[WebSocket] = set()
        self.admins: Set[WebSocket] = set()
        self.state = {
            "phase": "setup",
            "team_a": [None] * 5,
            "team_b": [None] * 5,
            "available_players": [],
            "draft_sequence": [],
            "turn_idx": 0,
            "banned": [],
            "champs": {"A": [], "B": []},
            "mode": "classic",
            "draft_type": "snake",
            "rolled_history": [],
            "last_fallback": False,
        }

    async def broadcast(self):
        dead = []
        payload = json.dumps({"type": "state", "data": self.state}, ensure_ascii=False)
        for ws in list(self.clients):
            try:
                await ws.send_text(payload)
            except Exception:
                dead.append(ws)
        for ws in dead:
            self.clients.discard(ws)
            self.admins.discard(ws)


rooms: Dict[str, Room] = {}


def get_or_create_room(room_id: str) -> Room:
    if room_id not in rooms:
        rooms[room_id] = Room(room_id)
    return rooms[room_id]


def _assign_champs(state: dict, reroll_roles: bool):
    team_a = list(state["team_a"])
    team_b = list(state["team_b"])
    if reroll_roles:
        random.shuffle(team_a)
        random.shuffle(team_b)
        state["team_a"] = team_a
        state["team_b"] = team_b

    state["banned"] = []
    used = set()
    history = set(state["rolled_history"])
    fallback = False
    champs = {"A": [], "B": []}

    for team_key, team in [("A", team_a), ("B", team_b)]:
        for i, player in enumerate(team):
            if player is None:
                champs[team_key].append([])
                continue
            role = ROLES[i]
            avail = [c for c in CHAMPIONS_BY_ROLE[role] if c not in used and c not in history]
            if len(avail) < 3:
                avail = [c for c in CHAMPIONS_BY_ROLE[role] if c not in used]
                fallback = True
                if len(avail) < 3:
                    avail = list(CHAMPIONS_BY_ROLE[role])
            random.shuffle(avail)
            picked = avail[:3]
            for c in picked:
                used.add(c)
                history.add(c)
            champs[team_key].append(picked)

    state["rolled_history"] = list(history)
    state["champs"] = champs
    state["last_fallback"] = fallback


def _start_draft(state: dict, data: dict):
    if state["phase"] != "setup":
        return
    players = [p.strip() for p in data.get("players", []) if p.strip()]
    if len(players) != 10:
        return

    mode = data.get("mode", "classic")
    draft_type = data.get("draft_type", "snake")
    state["mode"] = mode
    state["draft_type"] = draft_type
    state["rolled_history"] = []
    state["banned"] = []
    state["champs"] = {"A": [], "B": []}
    state["last_fallback"] = False

    if draft_type == "random":
        random.shuffle(players)
        state["team_a"] = players[:5]
        state["team_b"] = players[5:]
        state["available_players"] = []
        state["draft_sequence"] = []
        state["phase"] = "results"
        if mode == "random_3":
            _assign_champs(state, reroll_roles=False)
        return

    cap1, cap2 = players[0], players[1]
    available = players[2:]
    state["team_a"] = [cap1, None, None, None, None]
    state["team_b"] = [cap2, None, None, None, None]
    state["available_players"] = available
    state["draft_sequence"] = (
        ["A", "B", "B", "A", "A", "B", "B", "A"] if draft_type == "snake"
        else ["A", "B", "A", "B", "A", "B", "A", "B"]
    )
    state["turn_idx"] = 0
    state["phase"] = "drafting"


def _pick(state: dict, player: str):
    if state["phase"] != "drafting":
        return
    if player not in state["available_players"]:
        return
    team_key = state["draft_sequence"][state["turn_idx"]]
    team = state["team_a"] if team_key == "A" else state["team_b"]
    for i in range(5):
        if team[i] is None:
            team[i] = player
            break
    state["available_players"].remove(player)
    state["turn_idx"] += 1
    if state["turn_idx"] >= len(state["draft_sequence"]):
        state["phase"] = "results"
        if state["mode"] == "random_3":
            _assign_champs(state, reroll_roles=False)


def _swap_role(state: dict, team_key: str, from_idx: int, to_role: str):
    try:
        to_idx = ROLES.index(to_role)
    except ValueError:
        return
    if from_idx == to_idx:
        return
    if not (0 <= from_idx < 5 and 0 <= to_idx < 5):
        return
        
    # Вот эти две строки вы потеряли — они и меняют ники местами:
    team = state["team_a"] if team_key == "A" else state["team_b"]
    team[from_idx], team[to_idx] = team[to_idx], team[from_idx]


def _find_champ_slot(state: dict, champ: str):
    """Возвращает (team_key, slot_index), где лежит этот чемпион, или (None, None)."""
    for team_key in ("A", "B"):
        champs = state.get("champs", {}).get(team_key, [])
        for i, slot_champs in enumerate(champs):
            if champ in slot_champs:
                return team_key, i
    return None, None


def _set_ban(state: dict, champ: str, banned: bool):
    if banned:
        # Снимаем бан с любого другого героя ЭТОГО ЖЕ игрока
        team_key, slot_idx = _find_champ_slot(state, champ)
        if team_key is not None:
            slot_champs = set(state["champs"][team_key][slot_idx])
            state["banned"] = [c for c in state["banned"] if c not in slot_champs]
        if champ not in state["banned"]:
            state["banned"].append(champ)
    else:
        if champ in state["banned"]:
            state["banned"].remove(champ)


def _shuffle_team_no_same_role(team, prev_roles, max_attempts=500):
    """Перемешать игроков внутри команды так, чтобы никто не остался на прежней роли."""
    team = list(team)
    for _ in range(max_attempts):
        random.shuffle(team)
        ok = True
        for i, p in enumerate(team):
            if p and prev_roles.get(p) == i:
                ok = False
                break
        if ok:
            return team
    return team


def _shuffle_all_no_same_role(all_players, prev_roles, max_attempts=1000):
    """Перемешать 10 игроков в 2 команды так, чтобы никто не остался на прежней роли."""
    all_players = list(all_players)
    if not all_players:
        return all_players
    for _ in range(max_attempts):
        random.shuffle(all_players)
        ok = True
        for i, p in enumerate(all_players):
            # i%5 = индекс роли (0..4) в новой команде
            if prev_roles.get(p) == (i % 5):
                ok = False
                break
        if ok:
            return all_players
    return all_players


def _reroll(state: dict, mode: str):
    """
    mode:
      'champs'           - только чемпионы (роли/команды не трогаем)
      'roles_and_champs' - чемпионы + перемешивание ролей ВНУТРИ команд
      'all'              - чемпионы + полное перемешивание всех 10 игроков (могут поменяться команды)
      'all_role_change'  - то же что 'all', но ГАРАНТИЯ что никто не получит прежнюю роль
    """
    if state["phase"] != "results":
        return

    # Запоминаем прежние роли (индекс 0..4 для каждого игрока)
    prev_roles = {}
    for i, p in enumerate(state["team_a"]):
        if p:
            prev_roles[p] = i
    for i, p in enumerate(state["team_b"]):
        if p:
            prev_roles[p] = i

    if mode == 'champs':
        pass
    elif mode == 'roles_and_champs':
        random.shuffle(state["team_a"])
        random.shuffle(state["team_b"])
    elif mode == 'all':
        all_players = [p for p in state["team_a"] + state["team_b"] if p]
        random.shuffle(all_players)
        state["team_a"] = all_players[:5]
        state["team_b"] = all_players[5:]
    elif mode == 'all_role_change':
        all_players = [p for p in state["team_a"] + state["team_b"] if p]
        all_players = _shuffle_all_no_same_role(all_players, prev_roles)
        state["team_a"] = all_players[:5]
        state["team_b"] = all_players[5:]
    else:
        return

    if state["mode"] == "random_3":
        _assign_champs(state, reroll_roles=False)
    else:
        state["banned"] = []


def _reset(state: dict):
    state.update({
        "phase": "setup",
        "team_a": [None] * 5,
        "team_b": [None] * 5,
        "available_players": [],
        "draft_sequence": [],
        "turn_idx": 0,
        "banned": [],
        "champs": {"A": [], "B": []},
        "mode": "classic",
        "draft_type": "snake",
        "rolled_history": [],
        "last_fallback": False,
    })


async def handle_action(room: Room, ws: WebSocket, data: dict):
    action = data.get("action")
    state = room.state
    is_admin = ws in room.admins

    # Проверка прав: старт, пики, реролл и сброс — только для админа
    if action in ["start_draft", "pick", "reroll", "reset"]:
        if not is_admin:
            return

    if action == "start_draft":
        _start_draft(state, data)
    elif action == "pick":
        _pick(state, data.get("player", ""))
    elif action == "swap_role":
        _swap_role(state, data.get("team", "A"), int(data.get("from_index", 0)), data.get("to_role", ""))
    elif action == "set_ban":
        _set_ban(state, data.get("champ", ""), bool(data.get("banned", False)))
    elif action == "reroll":
        _reroll(state, data.get("mode", "champs"))
    elif action == "reset":
        _reset(state)
    else:
        return

    await room.broadcast()


@app.get("/")
async def index():
    return HTMLResponse(LANDING_HTML)


@app.post("/api/rooms")
async def create_room():
    room_id = uuid.uuid4().hex[:8]
    room = get_or_create_room(room_id)
    return {"room_id": room_id, "admin_token": room.admin_token}


@app.get("/room/{room_id}")
async def room_page(room_id: str):
    get_or_create_room(room_id)
    html = ROOM_HTML.replace("__ROOM_ID__", room_id)
    html = html.replace("__RU_TO_EN_JSON__", json.dumps(RU_TO_EN, ensure_ascii=False))
    return HTMLResponse(html)


@app.websocket("/ws/{room_id}")
async def ws_endpoint(ws: WebSocket, room_id: str, admin: str = None):
    await ws.accept()
    room = get_or_create_room(room_id)
    
    if admin and admin == room.admin_token:
        room.admins.add(ws)
    
    room.clients.add(ws)
    try:
        await ws.send_json({"type": "state", "data": room.state})
        while True:
            data = await ws.receive_json()
            await handle_action(room, ws, data)
    except WebSocketDisconnect:
        pass
    except Exception:
        pass
    finally:
        room.clients.discard(ws)
        room.admins.discard(ws)


@app.head("/")
async def head_root():
    return Response(status_code=200)


@app.get("/champ_images/{name}")
async def serve_image(name: str):
    if "." in name:
        name = name.rsplit(".", 1)[0]
    
    candidates = set()
    candidates.add(name)
    
    if name in RU_TO_EN:
        candidates.add(RU_TO_EN[name])
    else:
        for ru, en in RU_TO_EN.items():
            if en.lower() == name.lower():
                candidates.add(ru)
                break
    
    variants = set()
    for c in candidates:
        variants.add(c)
        variants.add(c.replace(" ", ""))
        variants.add(c.replace(" ", "_"))
        variants.add(c.replace("'", ""))
        variants.add(c.replace(" ", "").replace("'", ""))
        variants.add(c.replace(" ", "_").replace("'", ""))
        
    for v in variants:
        for ext in [".png", ".PNG", ".jpg", ".JPG", ".jpeg", ".webp"]:
            p = CHAMP_IMAGES_DIR / f"{v}{ext}"
            if p.is_file():
                return FileResponse(p)

    if CHAMP_IMAGES_DIR.is_dir():
        norm_variants = {v.lower().replace(" ", "").replace("'", "") for v in variants}
        for f in CHAMP_IMAGES_DIR.iterdir():
            if f.is_file() and f.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}:
                norm_stem = f.stem.lower().replace(" ", "").replace("'", "")
                if norm_stem in norm_variants:
                    return FileResponse(f)

    return Response(content=PLACEHOLDER_PNG, media_type="image/png")


LANDING_HTML = """<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<title>LoL Custom Drafter</title>
<style>
body{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;background:#1a1a1a;color:#eee;font-family:system-ui,sans-serif;}
.box{text-align:center;padding:40px 48px;background:#2b2b2b;border-radius:16px;box-shadow:0 8px 32px rgba(0,0,0,.6);max-width:480px;}
h1{margin:0 0 16px;font-size:28px;}
p{color:#888;margin-bottom:28px;line-height:1.5;}
button{background:#1f538d;color:white;border:none;padding:14px 36px;border-radius:8px;font-size:16px;font-weight:bold;cursor:pointer;transition:background .15s;}
button:hover{background:#2a6fb8;}
</style>
</head>
<body>
<div class="box">
<h1>🎮 LoL Custom Drafter</h1>
<p>Создай комнату, скинь ссылку друзьям. Только ты сможешь настраивать драфт, а друзья — менять роли и банить героев.</p>
<button onclick="createRoom()">Создать комнату</button>
</div>
<script>
async function createRoom(){
  const r = await fetch('/api/rooms',{method:'POST'});
  const j = await r.json();
  location.href='/room/'+j.room_id+'?admin='+j.admin_token;
}
</script>
</body>
</html>"""


ROOM_HTML = """<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>LoL Drafter</title>
<style>
*{box-sizing:border-box;}
body{margin:0;background:#1a1a1a;color:#eee;font-family:system-ui,sans-serif;}
.container{display:grid;grid-template-columns:320px 1fr;min-height:100vh;}
.sidebar{background:#2b2b2b;padding:20px;overflow-y:auto;border-right:1px solid #333;}
.sidebar h2{margin:0 0 4px;}
.room-id{color:#666;font-size:11px;font-family:monospace;margin-bottom:16px;word-break:break-all;}
.main{padding:24px;overflow-y:auto;}
.team{border:2px solid #1f538d;border-radius:12px;padding:12px;background:#242424;}
.team.red{border-color:#8b1a1a;}
.team-title{margin:0 0 12px;text-align:center;font-size:20px;}
.team .team-title{color:#4a9eff;}
.team.red .team-title{color:#ff4a4a;}
.card{background:#2b2b2b;padding:10px;border-radius:10px;margin:8px 0;display:flex;gap:10px;align-items:center;min-height:60px;}
.role-btn{background:#3a3a3a;color:white;border:none;padding:8px 12px;border-radius:8px;cursor:pointer;min-width:96px;font-weight:bold;font-size:12px;transition:background .15s;}
.role-btn:hover{background:#1f538d;}
.player-name{flex:1;font-weight:bold;font-size:15px;overflow:hidden;text-overflow:ellipsis;}
.champs{display:flex;gap:8px;}
.champ-slot{text-align:center;cursor:pointer;user-select:none;position:relative;transition:transform .1s;}
.champ-slot:hover{transform:scale(1.05);}
.champ-slot img{width:64px;height:64px;border-radius:6px;display:block;background:#333;}
.champ-slot.banned img{opacity:.35;filter:grayscale(.6);}
.champ-slot.banned::after{content:"✕";position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);color:#ff2828;font-size:36px;font-weight:bold;text-shadow:0 0 4px #000;pointer-events:none;}
.champ-name{font-size:10px;margin-top:2px;max-width:64px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;color:#aaa;}
.lbl{display:block;margin:10px 0 4px;font-size:13px;font-weight:bold;}
.sel{width:100%;padding:8px;background:#1a1a1a;color:white;border:1px solid #444;border-radius:6px;}
textarea{width:100%;background:#1a1a1a;color:white;border:1px solid #444;border-radius:6px;padding:8px;font-family:monospace;font-size:12px;resize:vertical;}
.btn-primary{background:#1f538d;color:white;border:none;padding:12px;border-radius:8px;width:100%;cursor:pointer;font-weight:bold;font-size:14px;margin-top:16px;transition:background .15s;}
.btn-primary:hover{background:#2a6fb8;}
.btn-danger{background:#8b0000;color:white;border:none;padding:10px;border-radius:8px;width:100%;cursor:pointer;font-weight:bold;margin-top:8px;transition:background .15s;}
.btn-danger:hover{background:#b22222;}
.btn-secondary{background:#444;color:white;border:none;padding:10px;border-radius:8px;width:100%;cursor:pointer;margin-top:8px;transition:background .15s;}
.btn-secondary:hover{background:#555;}
.btn-option{display:block;width:100%;background:#3a3a3a;color:white;border:none;padding:10px 14px;border-radius:6px;margin:4px 0;cursor:pointer;text-align:left;font-size:13px;transition:background .15s;}
.btn-option:hover{background:#1f538d;}
.hint{color:#666;font-size:11px;margin:10px 0 0;line-height:1.4;}
.modal{position:fixed;inset:0;background:rgba(0,0,0,.75);display:none;align-items:center;justify-content:center;z-index:100;}
.modal.open{display:flex;}
.modal-content{background:#2b2b2b;padding:24px;border-radius:12px;min-width:320px;max-width:90vw;}
.modal-content h3{margin:0 0 12px;}
.team-grid{display:grid;grid-template-columns:1fr 1fr;gap:20px;}
@media(max-width:900px){.container{grid-template-columns:1fr;}.team-grid{grid-template-columns:1fr;}}
</style>
</head>
<body>
<div class="container">
<div class="sidebar">
<h2>🎮 LoL Drafter</h2>
<div class="room-id">Комната: __ROOM_ID__</div>
<button class="btn-secondary" onclick="copyLink()">📋 Скопировать ссылку для друзей</button>
<div id="controls" style="margin-top:16px;"></div>
</div>
<div class="main">
<div id="board">Загрузка...</div>
</div>
</div>

<div class="modal" id="roleModal">
<div class="modal-content">
<h3>Выбери роль</h3>
<div id="roleOptions"></div>
<button class="btn-secondary" onclick="closeRoleModal()">Отмена</button>
</div>
</div>

<script>
const ROOM_ID = "__ROOM_ID__";
const ROLES = ["Топ","Лес","Мид","Адк","Поддержка"];
const RU_TO_EN = __RU_TO_EN_JSON__;

const urlParams = new URLSearchParams(location.search);
const ADMIN_TOKEN = urlParams.get('admin') || '';
const IS_ADMIN = ADMIN_TOKEN !== '';

let state = null;
let ws = null;
let reconnectTimer = null;

function esc(s){return String(s).replace(/[&<>"']/g, c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));}

function imgUrl(ru){
  return `/champ_images/${encodeURIComponent(ru)}.png`;
}

function connect(){
  const proto = location.protocol === 'https:' ? 'wss:' : 'ws:';
  const wsUrl = `${proto}//${location.host}/ws/${ROOM_ID}` + (ADMIN_TOKEN ? `?admin=${ADMIN_TOKEN}` : '');
  ws = new WebSocket(wsUrl);
  ws.onmessage = (e)=>{
    try{
      const msg = JSON.parse(e.data);
      if(msg.type === 'state'){state = msg.data; render();}
    }catch(err){console.error(err);}
  };
  ws.onclose = ()=>{
    document.getElementById('board').innerHTML = '<div style="padding:40px;color:#888;text-align:center;">🔄 Переподключение...</div>';
    if(reconnectTimer) clearTimeout(reconnectTimer);
    reconnectTimer = setTimeout(connect, 1500);
  };
  ws.onerror = ()=>{try{ws.close();}catch(e){}};
}

function send(action){
  if(ws && ws.readyState === 1) ws.send(JSON.stringify(action));
}

function copyLink(){
  const plainUrl = location.protocol + '//' + location.host + '/room/' + ROOM_ID;
  navigator.clipboard.writeText(plainUrl)
    .then(()=>alert('Ссылка для друзей скопирована! (у них не будет прав на старт и пики)'))
    .catch(()=>prompt('Скопируй ссылку для друзей:', plainUrl));
}

function renderControls(){
  const el = document.getElementById('controls');
  let html = '';

  if(state.phase === 'setup'){
    if(!IS_ADMIN){
      html += '<p class="hint" style="color:#aaa;">Ожидание, пока создатель комнаты настроит и запустит драфт...</p>';
    } else {
      html += '<label class="lbl">Игроки (ровно 10, по одному в строке):</label>';
      html += '<textarea id="playersInput" rows="12" placeholder="Игрок 1&#10;Игрок 2&#10;...&#10;Игрок 10"></textarea>';
      html += '<label class="lbl">Режим:</label>';
      html += '<select id="modeInput" class="sel">';
      html += '<option value="classic">Классика (только команды)</option>';
      html += '<option value="random_3">Рандом 3 героев</option>';
      html += '</select>';
      html += '<label class="lbl">Тип драфта:</label>';
      html += '<select id="draftTypeInput" class="sel">';
      html += '<option value="snake">Змейка (1-2-2-2-2-1)</option>';
      html += '<option value="one_by_one">По одному</option>';
      html += '<option value="random">Случайно (без капитанов)</option>';
      html += '</select>';
      html += '<button class="btn-primary" onclick="startDraft()">🚀 НАЧАТЬ ДРАФТ</button>';
      html += '<p class="hint">Первые два игрока станут капитанами.</p>';
    }
  } else if(state.phase === 'drafting'){
    const turn = state.draft_sequence[state.turn_idx];
    const name = turn === 'A' ? '🔵 Team 1' : '🔴 Team 2';
    const color = turn === 'A' ? '#4a9eff' : '#ff4a4a';
    html += `<h3 style="color:${color};margin-top:0;">Ход: ${name}</h3>`;
    
    if(IS_ADMIN){
      html += '<label class="lbl">Пул игроков:</label>';
      for(const p of state.available_players){
        html += `<button class="btn-option" data-player="${esc(p)}" onclick="pick(this)">${esc(p)}</button>`;
      }
    } else {
      html += '<p class="hint" style="color:#aaa;">Создатель комнаты выбирает игроков. Вы можете менять роли кнопками на карточках.</p>';
    }
  } else if(state.phase === 'results'){
    if(state.mode === 'random_3'){
      html += `<p style="color:#888;font-size:12px;">📜 История рероллов: ${state.rolled_history.length} героев</p>`;
    }

    if(IS_ADMIN){
      if(state.mode === 'random_3'){
        html += '<button class="btn-secondary" onclick="reroll(\'champs\')">🎲 Реролл героев</button>';
        html += '<button class="btn-secondary" onclick="reroll(\'roles_and_champs\')">🔄 Реролл ролей и героев</button>';
      } else {
        html += '<button class="btn-secondary" onclick="reroll(\'roles_and_champs\')">🔄 Реролл ролей</button>';
      }
      html += '<button class="btn-danger" onclick="reroll(\'all\')">🎲 Реролл всего</button>';
      html += '<button class="btn-danger" onclick="reroll(\'all_role_change\')">🔥 Реролл всего + смена роли</button>';
    }

    if(state.mode === 'random_3' && state.last_fallback){
      html += '<p style="color:#FF6347;font-size:11px;">⚠️ Пул истории почти исчерпан</p>';
    }
    html += '<p class="hint">Клик по герою — забанить/разбанить (можно только одного из трёх). Кнопка роли — поменять позиции.</p>';
  }

  if(IS_ADMIN){
    html += '<button class="btn-secondary" style="margin-top:20px;" onclick="resetAll()">❌ Сброс</button>';
  }
  el.innerHTML = html;
}

function renderBoard(){
  const el = document.getElementById('board');
  el.innerHTML = `<div class="team-grid">${renderTeamBox('A','🔵 Team 1','')}${renderTeamBox('B','🔴 Team 2','red')}</div>`;
}

function renderTeamBox(teamKey, title, extraCls){
  const team = teamKey === 'A' ? state.team_a : state.team_b;
  const champs = (state.champs && state.champs[teamKey]) || [];
  const showChamps = state.phase === 'results' && state.mode === 'random_3' && champs.length > 0;

  let html = `<div class="team ${extraCls}"><h2 class="team-title">${title}</h2>`;
  for(let i=0;i<5;i++){
    const player = team[i];
    html += '<div class="card">';
    html += `<button class="role-btn" data-team="${teamKey}" data-idx="${i}" onclick="openRoleModal(this)">${ROLES[i]}</button>`;
    html += `<div class="player-name">${player ? esc(player) : '<span style="color:#666;">—</span>'}</div>`;

    if(showChamps && champs[i] && champs[i].length){
      html += '<div class="champs">';
      for(const champ of champs[i]){
        const isBanned = state.banned.includes(champ);
        html += `<div class="champ-slot ${isBanned?'banned':''}" data-champ="${esc(champ)}" onclick="toggleBan(this)" title="${esc(champ)}">`;
        html += `<img src="${imgUrl(champ)}" alt="${esc(champ)}" onerror="this.style.visibility='hidden'">`;
        html += `<div class="champ-name">${esc(champ)}</div>`;
        html += '</div>';
      }
      html += '</div>';
    }
    html += '</div>';
  }
  html += '</div>';
  return html;
}

function render(){
  if(!state) return;
  renderControls();
  renderBoard();
}

function startDraft(){
  const raw = document.getElementById('playersInput').value;
  const players = raw.split(String.fromCharCode(10)).map(x=>x.trim()).filter(x=>x);
  if(players.length !== 10){alert(`Нужно ровно 10 игроков (сейчас ${players.length})`); return;}
  const mode = document.getElementById('modeInput').value;
  const draft_type = document.getElementById('draftTypeInput').value;
  send({action:'start_draft', players, mode, draft_type});
}

function pick(el){ send({action:'pick', player:el.dataset.player}); }

function toggleBan(el){
  const champ = el.dataset.champ;
  const isBanned = state.banned.includes(champ);
  send({action:'set_ban', champ, banned:!isBanned});
}

function openRoleModal(el){
  const teamKey = el.dataset.team;
  const idx = parseInt(el.dataset.idx);
  const team = teamKey === 'A' ? state.team_a : state.team_b;
  let html = `<p style="color:#888;margin-top:0;">Игрок: <b>${team[idx] ? esc(team[idx]) : '—'}</b></p>`;
  for(const role of ROLES){
    html += `<button class="btn-option" data-team="${teamKey}" data-idx="${idx}" data-role="${esc(role)}" onclick="swapRole(this)">${role}</button>`;
  }
  document.getElementById('roleOptions').innerHTML = html;
  document.getElementById('roleModal').classList.add('open');
}

function closeRoleModal(){ document.getElementById('roleModal').classList.remove('open'); }

function swapRole(el){
  send({action:'swap_role', team:el.dataset.team, from_index:parseInt(el.dataset.idx), to_role:el.dataset.role});
  closeRoleModal();
}

function reroll(mode){ send({action:'reroll', mode: mode}); }
function resetAll(){ if(confirm('Сбросить всё?')) send({action:'reset'}); }

connect();
</script>
</body>
</html>"""
