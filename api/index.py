from flask import Flask, request, jsonify
import hmac, hashlib, requests, random, string, json
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

app = Flask(__name__)
HEX_KEY = bytes.fromhex("32656534343831396539623435393838343531343130363762323831363231383734643064356437616639643866376530306331653534373135623764316533")

# Daftar region yang di-support
VALID_REGIONS = ["ID", "IND", "ME", "VN", "TH", "BD", "PK", "TW", "CIS", "BR"]

@app.route('/gen', methods=['GET'])
def generate():
    # 1. Nangkep parameter region dari URL (misal: /gen?region=IND)
    # Kalau kosong, otomatis default ke "ID"
    req_region = request.args.get('region', 'ID').upper()
    
    # 2. Validasi region (kalau ngasal, balikin ke ID)
    region = req_region if req_region in VALID_REGIONS else "ID"
    
    # 3. Logic Garena Register (Sama kayak sebelumnya)
    rand_part = "".join(random.choices("0123456789ABCDEF", k=16))
    password = f"NDULLL_{rand_part}"
    payload = {"app_id": 100067, "client_type": 2, "password": password, "source": 2}
    body_json = json.dumps(payload, separators=(",", ":"))
    signature = hmac.new(HEX_KEY, body_json.encode("utf-8"), hashlib.sha256).hexdigest()
    
    headers = {
        "User-Agent": "GarenaMSDK/4.0.42(SM-A525F ;Android)",
        "Authorization": f"Signature {signature}",
        "Content-Type": "application/json; charset=utf-8"
    }
    
    try:
        resp = requests.post("https://100067.connect.garena.com/oauth/guest:register", headers=headers, data=body_json, timeout=10, verify=False)
        if resp.status_code == 200:
            uid = str(resp.json()['data']['uid'])
            
            # 4. Return JSON dengan region yang diminta
            return jsonify({
                "success": True,
                "region": region, # <-- Ini yang bikin regionnya dinamis
                "accounts": [{
                    "status": "success",
                    "uid": uid,
                    "account_id": uid,
                    "password": password,
                    "region": region
                }]
            })
    except Exception as e:
        pass
        
    return jsonify({"success": False, "message": "Garena Timeout/Down"}), 400
