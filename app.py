# app.py
import os
import json
import time
import requests
import sys
from flask import Flask, jsonify, render_template, request

# -------- Safe import for pyrebase (package name: pyrebase4, import as pyrebase) --------
try:
    import pyrebase
except Exception:
    print("Pyrebase import failed. Ensure pyrebase4 is installed in environment.", file=sys.stderr)
    raise

# -------- Firebase config (use env vars on Render) --------
firebaseConfig = {
    "apiKey": os.getenv("FIREBASE_API_KEY", "AIzaSyCLeZpk2aR8HB0mJ3FbLaXzZodQgPCA7CI"),
    "authDomain": os.getenv("FIREBASE_AUTH_DOMAIN", "ins-sha-allah.firebaseapp.com"),
    "databaseURL": os.getenv("FIREBASE_DB_URL", "https://ins-sha-allah-default-rtdb.firebaseio.com/"),
    "projectId": os.getenv("FIREBASE_PROJECT_ID", "ins-sha-allah"),
    "storageBucket": os.getenv("FIREBASE_STORAGE_BUCKET", "ins-sha-allah.appspot.com"),
    "messagingSenderId": os.getenv("FIREBASE_MSG_SENDER", "549417033239"),
    "appId": os.getenv("FIREBASE_APP_ID", "1:549417033239:web:5bad6498b90ef4d3530652"),
    "measurementId": os.getenv("FIREBASE_MEASUREMENT_ID", "G-0VL78076E8")
}

firebase = pyrebase.initialize_app(firebaseConfig)
db = firebase.database()

app = Flask(__name__, template_folder="templates")

# -------- ZoeData config (use env var) --------
ZOE_API_URL = os.getenv("ZOE_API_URL", "https://zoedata.ng/autobiz_vending_index.php")
ZOE_API_KEY = os.getenv("ZOEDATA_API_KEY", "maGMSJDxwxJjdJ9NOu8eckhLvbZM61f7D1r8ZMm1I8Nb6gstjoOZ8zjd5sQsZcfET1FRwstIR1UnVdjAaJkiBPXaL0iTrFdqw1Jxq5o53Ahn01fbGRNh3dpNYoFydD4d")  # set this in Render env

# -------- Full PLAN_MAPPING (as you provided) --------
PLAN_MAPPING = {
    # -------- MTN --------
    "MTN 500MB": {"options": [{"code": "mtn_sme2_500mb", "cost": 500}]},
    "MTN 1GB": {"options": [{"code": "mtn_sme_1gb", "cost": 750}, {"code": "mtn_sme2_1gb", "cost": 750}]},
    "MTN 1GB (3 DAYS)": {"options": [{"code": "mtn_1gb_weekly", "cost": 600}]},  # new
    "MTN 2GB": {"options": [{"code": "mtn_sme_2gb", "cost": 1500}, {"code": "mtn_sme2_2gb", "cost": 1500}]},
    "MTN 3GB": {"options": [{"code": "mtn_sme_3gb", "cost": 1700}, {"code": "mtn_sme2_3gb", "cost": 1700}]},
    "MTN 5GB": {"options": [{"code": "mtn_sme_5gb", "cost": 2300}, {"code": "mtn_sme2_5gb", "cost": 2300}]},
    "MTN 10GB": {"options": [{"code": "mtn_gifting_10gb_30days", "cost": 5000}]},

    # -------- GLO --------
    "GLO 200MB": {"options": [{"code": "glo_cg_200mb_14days", "cost": 200}]},
    "GLO 500MB": {"options": [{"code": "glo_cg_500mb_30days", "cost": 350}]},
    "GLO 1GB (3 DAYS)": {"options": [{"code": "glo_1gb3days", "cost": 400}]},
    "GLO 1GB (30 DAYS)": {"options": [{"code": "glo_cg_1gb_30days", "cost": 550}]},
    "GLO 3GB (7 DAYS)": {"options": [{"code": "glo_3gb7days", "cost": 1300}]},
    "GLO 5GB": {"options": [{"code": "glo_cg_5gb_30days", "cost": 2400}]},
    "GLO 29.5GB": {"options": [{"code": "glo_29_5gb30days", "cost": 7600}]},

    # -------- AIRTEL --------
    "AIRTEL 750MB": {"options": [{"code": "airtel_gifting_750mb_14days", "cost": 650}]},
    "AIRTEL 1GB": {"options": [{"code": "airtel_1gb7days", "cost": 850}]},  # new
    "AIRTEL 1GB (1 DAY)": {"options": [{"code": "airtel_binge_1gb1day", "cost": 600}]},  # new
    "AIRTEL 1.5GB": {"options": [{"code": "airtel_gifting_1_5gb_30days", "cost": 1200}]},
    "AIRTEL 1.5GB (2 DAYS)": {"options": [{"code": "airtel_1_5gb2days", "cost": 700}]},  # new
    "AIRTEL 2GB": {"options": [{"code": "airtel_2gb30days", "cost": 1600}]},
    "AIRTEL 3GB": {"options": [{"code": "airtel_3gb30days", "cost": 2100}]},
    "AIRTEL 4GB": {"options": [{"code": "airtel_4gb30days", "cost": 2600}]},
    "AIRTEL 5GB (2 DAYS)": {"options": [{"code": "airtel_5gb2days", "cost": 1600}]},
    "AIRTEL 5GB (7 DAYS)": {"options": [{"code": "airtel_5gb7days", "cost": 1700}]},  # new
    "AIRTEL 6GB (7 DAYS)": {"options": [{"code": "airtel_6gb_7days", "cost": 2600}]},
    "AIRTEL 6GB (30 DAYS)": {"options": [{"code": "airtel_gifting_6gb_30days", "cost": 2700}]},
    "AIRTEL 7GB (7 DAYS)": {"options": [{"code": "airtel_7gb_7days", "cost": 2200}]},
    "AIRTEL 10GB": {"options": [{"code": "airtel_10gb30days", "cost": 4000}]},
    "AIRTEL 300MB (2 DAYS)": {"options": [{"code": "airtel_300mb_2days", "cost": 230}]},  # new
    "AIRTEL 150MB (1 DAY)": {"options": [{"code": "airtel_150mb_1day", "cost": 100}]},  # new

    # -------- 9MOBILE --------
    "9MOBILE 500MB": {"options": [{"code": "9mobile_gifting_500mb_30days", "cost": 650}]},
    "9MOBILE 1GB": {"options": [{"code": "9mobile_gifting_1gb_30days", "cost": 1200}]},
    "9MOBILE 2GB": {"options": [{"code": "9mobile_gifting_2gb_30days", "cost": 2200}]},
    "9MOBILE 3GB": {"options": [{"code": "9mobile_gifting_3gb_30days", "cost": 3200}]},
    "9MOBILE 3.9GB+2GB Night (7 DAYS)": {"options": [{"code": "9mobile_3_9gb2gb_night7days", "cost": 1550}]},
    "9MOBILE 5GB": {"options": [{"code": "9mobile_gifting_5gb_30days", "cost": 5000}]},
}

# -------- Helpers --------
def parse_db_val(val):
    if val is None:
        return {}
    if isinstance(val, dict):
        return val
    if isinstance(val, str):
        try:
            return json.loads(val.replace("'", '"'))
        except Exception:
            return {}
    return {}

def get_orders_ref():
    """
    Some projects keep orders under `users/orders` and some keep them top-level `orders`.
    Try both so this app works with your DB.
    """
    try:
        test = db.child("users").child("orders").get().val()
        if test is not None:
            return db.child("users").child("orders")
    except Exception:
        pass
    return db.child("orders")

def _call_zoedata(product_code: str, phone_number: str, user_reference: str):
    """
    Call ZoeData (or similar) and return (ok:bool, response:dict_or_str)
    Accepts product_code (provider code), phone_number, and user_reference (order id).
    """
    payload = {
        "product_code": product_code,
        "phone_number": phone_number,
        "action": "vend",
        "user_reference": user_reference
    }
    headers = {"Content-Type": "application/json"}
    if ZOE_API_KEY:
        headers["Authorization"] = f"Bearer {ZOE_API_KEY}"

    try:
        resp = requests.post(ZOE_API_URL, json=payload, headers=headers, timeout=30)
    except Exception as e:
        return False, f"HTTP request failed: {e}"

    try:
        data = resp.json()
    except Exception:
        return False, f"Invalid JSON response (status {resp.status_code})"

    # Heuristics to decide success (covers many provider shapes)
    status_val = data.get("status") if isinstance(data, dict) else None
    text_status = (data.get("text_status") or "").upper() if isinstance(data, dict) else ""
    server_message = (data.get("server_message") or "") if isinstance(data, dict) else ""

    ok = False
    if isinstance(status_val, bool) and status_val is True:
        ok = True
    elif str(status_val).lower() in ("true", "successful", "111"):
        ok = True
    elif text_status in ("COMPLETED", "SUCCESS", "SUCCESSFUL"):
        ok = True
    elif "transaction was successful" in server_message.lower():
        ok = True

    return ok, data

def process_single_order(order_id, order_data):
    """
    Process one order: try plan mapping + provider call.
    Returns (ok, response) where ok=True means completed.
    """
    try:
        email = order_data.get("email", "")
        network_raw = order_data.get("network", "").strip()
        plan_raw = order_data.get("plan", "").strip()
        phone = order_data.get("phone number", "").strip() or order_data.get("phone", "").strip()

        # normalize
        if ":" in plan_raw:
            plan_raw = plan_raw.split(":")[0].strip()
        plan_key = f"{network_raw.upper()} {plan_raw.upper()}"

        if plan_key not in PLAN_MAPPING:
            order_data["status"] = "failed"
            order_data["provider_response"] = f"Unknown plan {plan_key}"
            db.child("users").child("orders").child(order_id).set(order_data)
            return False, "unknown plan"

        mapping = PLAN_MAPPING[plan_key]
        last_error, chosen_code, provider_response = None, None, None

        for opt in mapping["options"]:
            code = opt["code"]
            ok, resp_or_msg = _call_zoedata(code, phone, order_id)
            if ok:
                chosen_code, provider_response = code, resp_or_msg
                order_data["status"] = "completed"
                order_data["provider_product"] = chosen_code
                order_data["provider_response"] = provider_response
                break
            else:
                last_error = resp_or_msg
                time.sleep(0.4)

        if order_data.get("status") == "completed":
            db.child("users").child("orders").child(order_id).set(order_data)
            return True, provider_response

        # mark failed
        order_data["status"] = "failed"
        order_data["provider_response"] = last_error
        db.child("users").child("orders").child(order_id).set(order_data)
        return False, last_error

    except Exception as e:
        order_data["status"] = "failed"
        order_data["provider_response"] = str(e)
        db.child("users").child("orders").child(order_id).set(order_data)
        return False, str(e)


# -------- Routes --------
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/orders", methods=["GET"])
def api_get_orders():
    """
    Return list of orders. Works with both `users/orders` and top-level `orders`.
    """
    orders_ref = get_orders_ref()
    raw = orders_ref.get()
    result = []
    if raw.each():
        for o in raw.each():
            key = o.key()
            val = parse_db_val(o.val())
            result.append({
                "id": key,
                "phone": val.get("phone", val.get("phone number", "")),
                "plan": val.get("plan", ""),
                "network": val.get("network", ""),
                "status": val.get("status", "pending"),
                "auto": val.get("auto", False),
                "created_at": val.get("created_at", "")
            })
    return jsonify(result)

@app.route("/api/orders/<order_id>/approve", methods=["POST"])
def api_approve_order(order_id):
    """
    Manual approve: process a single order now.
    """
    ok, resp = process_single_order(order_id)
    if ok:
        return jsonify({"success": True, "result": resp})
    else:
        return jsonify({"success": False, "error": resp}), 400

@app.route("/api/process_pending_orders", methods=["GET"])
def api_process_pending_orders():
    """
    Scan orders in Firebase and process those that have status="auto".
    No popups, no blocking — just run and update DB.
    Can be triggered by:
      - frontend (refresh every 5s)
      - external ping (UptimeRobot)
    """
    orders_ref = db.child("users").child("orders")
    raw = orders_ref.get()
    processed, skipped = [], []

    if raw.each():
        for o in raw.each():
            oid = o.key()
            val = parse_db_val(o.val())
            status = val.get("status", "").lower()

            # ✅ Run only if status == auto
            if status == "auto":
                try:
                    ok, resp = process_single_order(oid, val)
                    processed.append({"id": oid, "ok": ok, "resp": resp})
                except Exception as e:
                    skipped.append({"id": oid, "reason": f"exception: {str(e)}"})
            else:
                skipped.append({"id": oid, "reason": f"status={status}"})

    return jsonify({"processed": processed, "skipped": skipped})


# -------- Run (dev) --------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=True)


