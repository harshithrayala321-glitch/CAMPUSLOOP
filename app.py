from email.message import EmailMessage
import os
import random
import smtplib
import time
from urllib.parse import quote
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "campus-loop-dev-secret")
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024

OTP_EXPIRY_SECONDS = int(os.environ.get("OTP_EXPIRY_SECONDS", "300"))

COLLEGES = [
    {"name": "VNRVJIET (Bachupally)", "domain": "vnrvjiet.in", "zone": "Bachupally – Kukatpally Cluster", "shuttle": "Route 04 · Miyapur – Bachupally", "locker": "Smart Locker #04 (Admin Block)"},
    {"name": "CBIT (Gandipet)", "domain": "cbit.ac.in", "zone": "Gandipet – Kokapet Cluster", "shuttle": "Route 11 · Mehdipatnam – Gandipet", "locker": "Smart Locker #09 (Canteen Plaza)"},
    {"name": "MGIT (Gandipet)", "domain": "mgit.ac.in", "zone": "Gandipet – Kokapet Cluster", "shuttle": "Route 11 · Mehdipatnam – Gandipet", "locker": "Smart Locker #10 (ECE Block)"},
    {"name": "JNTUH College of Engineering", "domain": "jntuh.ac.in", "zone": "Kukatpally Academic Hub", "shuttle": "Route 01 · KPHB Metro Loop", "locker": "Smart Locker #02 (Library Gate)"},
    {"name": "BITS Pilani Hyderabad Campus", "domain": "hyderabad.bits-pilani.ac.in", "zone": "Shamirpet – Jawaharnagar Cluster", "shuttle": "Route 18 · Secunderabad – Shameerpet", "locker": "Smart Locker #14 (Clock Tower)"},
    {"name": "Vasavi College of Engineering", "domain": "vce.ac.in", "zone": "Ibrahimbagh – Langar Houz Cluster", "shuttle": "Route 09 · Tolichowki Corridor", "locker": "Smart Locker #07 (Main Quad)"},
    {"name": "GRIET (Bachupally)", "domain": "griet.ac.in", "zone": "Bachupally – Kukatpally Cluster", "shuttle": "Route 04 · Miyapur – Bachupally", "locker": "Smart Locker #05 (Block 3)"},
    {"name": "CVR College of Engineering", "domain": "cvr.ac.in", "zone": "Ibrahimpatnam Cluster", "shuttle": "Route 22 · LB Nagar Express", "locker": "Smart Locker #19 (Central Plaza)"},
    {"name": "MLR Institute of Technology", "domain": "mlrinstitutions.ac.in", "zone": "Dundigal – Kompally Cluster", "shuttle": "Route 15 · Suchitra – Dundigal", "locker": "Smart Locker #12 (Innovation Hub)"},
    {"name": "IARE (Dundigal)", "domain": "iare.ac.in", "zone": "Dundigal – Kompally Cluster", "shuttle": "Route 15 · Suchitra – Dundigal", "locker": "Smart Locker #13 (Auditorium Bay)"},
    {"name": "CMR College of Engineering & Tech", "domain": "cmrcet.ac.in", "zone": "Kandlakoya – Kompally Cluster", "shuttle": "Route 16 · Medchal Highway", "locker": "Smart Locker #16 (Block A)"},
    {"name": "SNIST (Ghatkesar)", "domain": "sreenidhi.edu.in", "zone": "Ghatkesar – Uppal Corridor", "shuttle": "Route 21 · Uppal Metro – Ghatkesar", "locker": "Smart Locker #21 (Tech Park)"},
    {"name": "Anurag University", "domain": "anurag.edu.in", "zone": "Ghatkesar – Uppal Corridor", "shuttle": "Route 21 · Uppal Metro – Ghatkesar", "locker": "Smart Locker #22 (Library Foyer)"},
    {"name": "Vardhaman College of Engineering", "domain": "vardhaman.org", "zone": "Shamshabad Cluster", "shuttle": "Route 25 · Aramghar – Shamshabad", "locker": "Smart Locker #24 (Student Center)"},
    {"name": "Mahindra University", "domain": "mahindrauniversity.edu.in", "zone": "Bahadurpally – Jeedimetla Cluster", "shuttle": "Route 06 · Kukatpally – Bahadurpally", "locker": "Smart Locker #06 (E-Block)"},
    {"name": "IIIT Hyderabad", "domain": "iiit.ac.in", "zone": "Gachibowli IT Corridor", "shuttle": "Route 08 · Lingampally – Gachibowli", "locker": "Smart Locker #01 (Nilgiri Foyer)"},
    {"name": "University of Hyderabad", "domain": "uohyd.ac.in", "zone": "Gachibowli IT Corridor", "shuttle": "Route 08 · Lingampally – Gachibowli", "locker": "Smart Locker #03 (Shopping Complex)"},
    {"name": "Osmania University College of Engg", "domain": "osmania.ac.in", "zone": "Central Tarnaka – OU Cluster", "shuttle": "Route 03 · Tarnaka Metro Gate", "locker": "Smart Locker #18 (Main Porch)"},
    {"name": "MVSR Engineering College", "domain": "mvsrec.edu.in", "zone": "Nadergul – LB Nagar Cluster", "shuttle": "Route 23 · LB Nagar – Nadergul", "locker": "Smart Locker #20 (Mechanical Block)"},
    {"name": "Muffakham Jah College (MJCET)", "domain": "mjcollege.ac.in", "zone": "Banjara Hills Central Cluster", "shuttle": "Route 02 · Panjagutta Metro", "locker": "Smart Locker #08 (North Gate)"},
    {"name": "Stanley College of Engineering", "domain": "stanley.edu.in", "zone": "Abids – Central Cluster", "shuttle": "Route 05 · Nampally – Abids", "locker": "Smart Locker #11 (Lobby)"},
    {"name": "Methodist College of Engineering", "domain": "methodist.edu.in", "zone": "Abids – Central Cluster", "shuttle": "Route 05 · Nampally – Abids", "locker": "Smart Locker #15 (Block B)"},
    {"name": "KMIT (Narayanguda)", "domain": "kmit.in", "zone": "Narayanguda – Central Cluster", "shuttle": "Route 07 · Narayanaguda Metro", "locker": "Smart Locker #17 (Auditorium)"},
    {"name": "NGIT (Uppal)", "domain": "ngit.ac.in", "zone": "Ghatkesar – Uppal Corridor", "shuttle": "Route 20 · Uppal Ring Road", "locker": "Smart Locker #23 (Academic Block)"},
    {"name": "BVRIT Hyderabad (Bachupally)", "domain": "bvrithyderabad.edu.in", "zone": "Bachupally – Kukatpally Cluster", "shuttle": "Route 04 · Miyapur – Bachupally", "locker": "Smart Locker #25 (Main Gate)"},
    {"name": "BVRIT Narsapur", "domain": "bvrit.ac.in", "zone": "North Corridor Cluster", "shuttle": "Route 17 · Bachupally – Narsapur", "locker": "Smart Locker #26 (Vishnu Square)"},
    {"name": "GNITS (Shaikpet)", "domain": "gnits.ac.in", "zone": "Gachibowli – Tolichowki Cluster", "shuttle": "Route 10 · Raidurg Metro", "locker": "Smart Locker #27 (Admin Wing)"},
    {"name": "Guru Nanak Institutions", "domain": "gniindia.org", "zone": "Ibrahimpatnam Cluster", "shuttle": "Route 22 · LB Nagar Express", "locker": "Smart Locker #28 (Central Hub)"},
    {"name": "TKR College of Engineering", "domain": "tkrcet.ac.in", "zone": "Meerpet – LB Nagar Cluster", "shuttle": "Route 24 · LB Nagar – Meerpet", "locker": "Smart Locker #29 (Block 1)"},
    {"name": "St. Martin's Engineering College", "domain": "stmartins.ac.in", "zone": "Kompally – Dhulapally Cluster", "shuttle": "Route 15 · Suchitra – Kompally", "locker": "Smart Locker #30 (Library Gate)"},
    {"name": "Malla Reddy Engineering College", "domain": "mrec.ac.in", "zone": "Maisammaguda – Kompally Cluster", "shuttle": "Route 16 · Medchal Highway", "locker": "Smart Locker #31 (Main Canteen)"},
    {"name": "GITAM Hyderabad", "domain": "gitam.edu", "zone": "Rudraram – Patancheru Cluster", "shuttle": "Route 12 · Miyapur – Patancheru", "locker": "Smart Locker #32 (Knowledge Center)"},
    {"name": "KL University Hyderabad", "domain": "kluniversity.in", "zone": "Aziznagar – Moinabad Cluster", "shuttle": "Route 14 · Mehdipatnam – Moinabad", "locker": "Smart Locker #33 (Block A)"},
    {"name": "ICFAI Tech (IFHE)", "domain": "icfai.org", "zone": "Shankarpally Corridor", "shuttle": "Route 13 · Gachibowli – Shankarpally", "locker": "Smart Locker #34 (Academic Quad)"},
    {"name": "Woxsen University", "domain": "woxsen.edu.in", "zone": "Sadashivpet – West Corridor", "shuttle": "Route 19 · Patancheru Express", "locker": "Smart Locker #35 (Admin Hub)"},
    {"name": "NMIMS Hyderabad", "domain": "nmims.edu", "zone": "Jadcherla – South Corridor", "shuttle": "Route 26 · Shamshabad Express", "locker": "Smart Locker #36 (Student Lounge)"},
]

BLOCKED_DOMAINS = {
    "gmail.com", "yahoo.com", "outlook.com", "hotmail.com",
    "icloud.com", "proton.me", "protonmail.com", "live.com"
}


def make_svg_card(label: str, subtitle: str, bg1: str, bg2: str) -> str:
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="600" height="380">'
        f'<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="{bg1}"/><stop offset="100%" stop-color="{bg2}"/>'
        f'</linearGradient></defs>'
        f'<rect width="600" height="380" fill="url(#g)"/>'
        f'<rect x="36" y="36" width="528" height="308" rx="22" fill="rgba(255,255,255,0.12)" stroke="rgba(255,255,255,0.28)"/>'
        f'<text x="300" y="180" fill="#ffffff" font-family="system-ui,sans-serif" font-size="28" font-weight="800" text-anchor="middle">{label}</text>'
        f'<text x="300" y="218" fill="#e2e8f0" font-family="system-ui,sans-serif" font-size="16" font-weight="600" text-anchor="middle">{subtitle}</text>'
        f'</svg>'
    )
    return "data:image/svg+xml;charset=utf-8," + quote(svg)


def send_email_alert(to_email: str, subject: str, body: str) -> bool:
    smtp_host = os.environ.get("SMTP_HOST")
    smtp_user = os.environ.get("SMTP_USER")
    smtp_pass = os.environ.get("SMTP_PASS")
    smtp_port = int(os.environ.get("SMTP_PORT", "587"))
    if not (smtp_host and smtp_user and smtp_pass):
        return False
    try:
        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = smtp_user
        msg["To"] = to_email
        msg.set_content(body)
        with smtplib.SMTP(smtp_host, smtp_port, timeout=5) as server:
            server.starttls()
            server.login(smtp_user, smtp_pass)
            server.send_message(msg)
        return True
    except Exception:
        return False


def push_notification(recipient_email: str, notif_type: str, title: str, message: str, pin: int):
    recipient_email = recipient_email.strip().lower()
    entry = {
        "id": f"notif-{int(time.time() * 1000)}-{random.randint(10, 99)}",
        "recipient": recipient_email,
        "type": notif_type,
        "title": title,
        "message": message,
        "pin": pin,
        "read": False,
        "timestamp": "Just now",
    }
    NOTIFICATIONS.insert(0, entry)
    send_email_alert(recipient_email, f"[Campus Loop] {title}", f"{message}\n\nSmart Locker PIN: {pin}")
    return entry


PENDING_OTPS = {}
USERS = {}
NOTIFICATIONS = []

GEAR_REQUESTS = [
    {
        "id": "req-1",
        "college": "VNRVJIET (Bachupally)",
        "category": "Lab Kits",
        "title": "8051 Microcontroller & Keil Programmer Kit",
        "notes": "Needed tomorrow 10 AM – 1 PM for Embedded Systems lab.",
        "offered_price": 50,
        "requester": "25071a04m3@vnrvjiet.in",
        "fulfilled": False,
        "fulfilled_by": None,
    },
    {
        "id": "req-2",
        "college": "CBIT (Gandipet)",
        "category": "Calculators",
        "title": "Casio fx-991ES Plus / ClassWiz Calculator",
        "notes": "Needed for Mid-2 Engineering Mathematics exam.",
        "offered_price": 30,
        "requester": "160123735012@cbit.ac.in",
        "fulfilled": False,
        "fulfilled_by": None,
    },
]

ITEMS = [
    {
        "id": "item-1",
        "college": "VNRVJIET (Bachupally)",
        "category": "Calculators",
        "title": "Casio fx-991EX ClassWiz Scientific Calculator",
        "desc": "Exam-approved non-programmable calculator with solar + battery backup and slide case.",
        "price": 30,
        "lender": "25071a04r8@vnrvjiet.in",
        "handoff": "Smart Locker #04 · Box B-2",
        "photos": [
            make_svg_card("Casio fx-991EX ClassWiz", "Front Keypad · Verified Working", "#0f766e", "#115e59"),
            make_svg_card("Protective Slide Case", "Back Solar Cell & Serial Tag", "#1e293b", "#334155"),
        ],
    },
    {
        "id": "item-2",
        "college": "VNRVJIET (Bachupally)",
        "category": "Lab Kits",
        "title": "Digital Logic & Breadboard Trainer Kit",
        "desc": "830-point solderless breadboard, 74xx logic ICs, jumper wires, and 5V regulated supply.",
        "price": 55,
        "lender": "25071a04m5@vnrvjiet.in",
        "handoff": "Route 04 · Miyapur – Bachupally Shuttle",
        "photos": [
            make_svg_card("Digital Logic Breadboard Kit", "Includes 7400/7408/7432 Gates", "#0369a1", "#075985"),
            make_svg_card("Jumper Wire & IC Organizer", "Tested on Lab Oscilloscope", "#1d4ed8", "#1e3a8a"),
        ],
    },
    {
        "id": "item-3",
        "college": "CBIT (Gandipet)",
        "category": "Hardware",
        "title": "Arduino Uno R3 + Ultrasonic & IR Sensor Pack",
        "desc": "Complete microcontroller mini-project bundle with USB cable, servo motor, and HC-SR04.",
        "price": 65,
        "lender": "160123733041@cbit.ac.in",
        "handoff": "Smart Locker #09 · Canteen Plaza",
        "photos": [
            make_svg_card("Arduino Uno R3 + Sensors", "USB Cable & Breadboard Included", "#b45309", "#78350f"),
            make_svg_card("Sensor Module Close-Up", "HC-SR04 + SG90 Micro Servo", "#374151", "#111827"),
        ],
    },
    {
        "id": "item-4",
        "college": "JNTUH College of Engineering",
        "category": "Textbooks",
        "title": "Signals & Systems (Oppenheim) + Lab Manual",
        "desc": "Clean paperback edition with solved previous mid-semester question papers.",
        "price": 25,
        "lender": "23011a0419@jntuh.ac.in",
        "handoff": "Smart Locker #02 · Library Gate",
        "photos": [
            make_svg_card("Signals & Systems · Oppenheim", "2nd Edition · Clean Pages", "#4338ca", "#312e81"),
        ],
    },
]


def get_user_notifications(email: str):
    return [n for n in NOTIFICATIONS if n["recipient"] == email.lower()]


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/colleges", methods=["GET"])
def get_colleges():
    return jsonify({"colleges": COLLEGES})


@app.route("/api/auth/send-otp", methods=["POST"])
def send_otp():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()

    if "@" not in email:
        return jsonify({"error": "Enter a valid institutional email address."}), 400

    domain = email.split("@", 1)[1]
    if domain in BLOCKED_DOMAINS:
        return jsonify({
            "error": f"Personal email domain (@{domain}) is blocked. Use a certified Hyderabad college email."
        }), 403

    matched = next(
        (c for c in COLLEGES if domain == c["domain"] or domain.endswith("." + c["domain"])),
        None,
    )
    if not matched:
        return jsonify({
            "error": f"@{domain} is not in the 36 certified Greater Hyderabad college registry."
        }), 403

    otp_code = f"{random.randint(100000, 999999)}"
    PENDING_OTPS[email] = {
        "otp": otp_code,
        "college": matched,
        "expires_at": time.time() + OTP_EXPIRY_SECONDS,
    }

    return jsonify({
        "message": f"6-digit OTP sent to {email} ({matched['name']})",
        "college": matched,
        "dev_otp": otp_code,
    })


@app.route("/api/auth/verify-otp", methods=["POST"])
def verify_otp():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    otp = (data.get("otp") or "").strip()

    record = PENDING_OTPS.get(email)
    if not record:
        return jsonify({"error": "No pending OTP found for this email. Request a new code."}), 400

    if time.time() > record["expires_at"]:
        return jsonify({"error": "OTP expired. Please request a new code."}), 400

    if otp != record["otp"]:
        return jsonify({"error": "Invalid 6-digit OTP. Check the code and try again."}), 401

    del PENDING_OTPS[email]

    user = USERS.setdefault(email, {
        "email": email,
        "college": record["college"],
        "rentals": [],
        "milestones": [
            {"id": 1, "label": "Institutional Email & 6-Digit OTP Verified", "done": True},
            {"id": 2, "label": "Greater Hyderabad Campus Zone & Shuttle Bound", "done": True},
            {"id": 3, "label": "Smart Locker Pickup PIN Preferences Configured", "done": True},
            {"id": 4, "label": "First Rental Booking, Request, or Listing Completed", "done": False},
        ],
    })

    return jsonify({"user": user, "notifications": get_user_notifications(email)})


@app.route("/api/notifications", methods=["GET"])
def list_notifications():
    email = (request.args.get("email") or "").strip().lower()
    return jsonify({"notifications": get_user_notifications(email)})


@app.route("/api/notifications/read", methods=["POST"])
def mark_notifications_read():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    for n in NOTIFICATIONS:
        if n["recipient"] == email:
            n["read"] = True
    return jsonify({"notifications": get_user_notifications(email)})


@app.route("/api/items", methods=["GET"])
def list_items():
    college_name = request.args.get("college", "")
    category = request.args.get("category", "All")

    filtered = [
        item for item in ITEMS
        if category == "All" or item["category"] == category
    ]
    filtered.sort(key=lambda item: 0 if item["college"] == college_name else 1)

    return jsonify({"items": filtered})


@app.route("/api/items", methods=["POST"])
def create_item():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    title = (data.get("title") or "").strip()

    if not email or email not in USERS:
        return jsonify({"error": "Verified institutional session required."}), 401
    if not title:
        return jsonify({"error": "Item title is required."}), 400

    college_name = data.get("college") or USERS[email]["college"]["name"]
    category = data.get("category") or "Calculators"
    price = int(data.get("price") or 30)
    handoff = (data.get("handoff") or USERS[email]["college"]["locker"]).strip()
    photos = data.get("photos") or []

    if not photos:
        photos = [make_svg_card(title, f"{college_name} · Verified Gear", "#0f766e", "#1e293b")]

    new_item = {
        "id": f"item-{int(time.time() * 1000)}",
        "college": college_name,
        "category": category,
        "title": title,
        "desc": f"Listed by {email} for peer-to-peer campus exchange.",
        "price": price,
        "lender": email,
        "handoff": handoff,
        "photos": photos,
    }
    ITEMS.insert(0, new_item)
    USERS[email]["milestones"][3]["done"] = True

    return jsonify({"item": new_item, "user": USERS[email]}), 201


@app.route("/api/items/<item_id>/reserve", methods=["POST"])
def reserve_item(item_id: str):
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()

    if not email or email not in USERS:
        return jsonify({"error": "Verified institutional session required."}), 401

    item = next((i for i in ITEMS if i["id"] == item_id), None)
    if not item:
        return jsonify({"error": "Listing not found."}), 404

    locker_pin = random.randint(1000, 9999)
    booking = {
        "item_id": item["id"],
        "title": item["title"],
        "handoff": item["handoff"],
        "pin": locker_pin,
    }

    USERS[email]["rentals"].insert(0, booking)
    USERS[email]["milestones"][3]["done"] = True

    lender_alert = push_notification(
        recipient_email=item["lender"],
        notif_type="reservation",
        title=f"Drop-Off Alert: {item['title']}",
        message=f"{email} reserved your gear. Place it at {item['handoff']} using Locker PIN #{locker_pin}.",
        pin=locker_pin,
    )

    return jsonify({
        "booking": booking,
        "user": USERS[email],
        "lender_alert": lender_alert,
        "notifications": get_user_notifications(email),
    })


@app.route("/api/requests", methods=["GET"])
def list_requests():
    college_name = request.args.get("college", "")
    open_reqs = [r for r in GEAR_REQUESTS if not r["fulfilled"]]
    open_reqs.sort(key=lambda r: 0 if r["college"] == college_name else 1)
    return jsonify({"requests": open_reqs})


@app.route("/api/requests", methods=["POST"])
def create_request():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    title = (data.get("title") or "").strip()

    if not email or email not in USERS:
        return jsonify({"error": "Verified institutional session required."}), 401
    if not title:
        return jsonify({"error": "Requested item name is required."}), 400

    req_entry = {
        "id": f"req-{int(time.time() * 1000)}",
        "college": data.get("college") or USERS[email]["college"]["name"],
        "category": data.get("category") or "Calculators",
        "title": title,
        "notes": (data.get("notes") or "Needed for upcoming lab/exam.").strip(),
        "offered_price": int(data.get("offered_price") or 35),
        "requester": email,
        "fulfilled": False,
        "fulfilled_by": None,
    }
    GEAR_REQUESTS.insert(0, req_entry)
    USERS[email]["milestones"][3]["done"] = True

    return jsonify({"request": req_entry, "user": USERS[email]}), 201


@app.route("/api/requests/<req_id>/fulfill", methods=["POST"])
def fulfill_request(req_id: str):
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()

    if not email or email not in USERS:
        return jsonify({"error": "Verified institutional session required."}), 401

    req_item = next((r for r in GEAR_REQUESTS if r["id"] == req_id), None)
    if not req_item:
        return jsonify({"error": "Gear request not found."}), 404
    if req_item["fulfilled"]:
        return jsonify({"error": "This request was already fulfilled by another student."}), 400

    req_item["fulfilled"] = True
    req_item["fulfilled_by"] = email
    handoff = USERS[email]["college"]["locker"]
    locker_pin = random.randint(1000, 9999)

    new_item = {
        "id": f"item-{int(time.time() * 1000)}",
        "college": req_item["college"],
        "category": req_item["category"],
        "title": req_item["title"],
        "desc": f"Fulfilled campus request for {req_item['requester']} by {email}.",
        "price": req_item["offered_price"],
        "lender": email,
        "handoff": handoff,
        "photos": [make_svg_card(req_item["title"], f"Fulfilled by {email}", "#0f766e", "#115e59")],
    }
    ITEMS.insert(0, new_item)
    USERS[email]["milestones"][3]["done"] = True

    requester_alert = push_notification(
        recipient_email=req_item["requester"],
        notif_type="fulfillment",
        title=f"Request Matched: {req_item['title']}",
        message=f"{email} has your requested item ready at {handoff}. Pickup PIN: #{locker_pin}.",
        pin=locker_pin,
    )

    return jsonify({
        "item": new_item,
        "requester_alert": requester_alert,
        "user": USERS[email],
        "notifications": get_user_notifications(email),
    })


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(debug=True, port=port)
