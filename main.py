from flask import Flask, render_template_string, request
import telnetlib
import time

HOST = "192.168.0.30"
PORT = 8102
TIMEOUT = 2

app = Flask(__name__)

HTML = """
<!doctype html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Pioneer Control</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            background: linear-gradient(135deg, #1e1e2f, #2c2c54);
            color: white;
            text-align: center;
            padding: 40px;
        }
        h1 {
            margin-bottom: 30px;
        }
        .container {
            background: rgba(255,255,255,0.05);
            padding: 30px;
            border-radius: 20px;
            display: inline-block;
            box-shadow: 0 10px 30px rgba(0,0,0,0.3);
        }
        button {
            margin: 10px;
            padding: 15px 25px;
            border: none;
            border-radius: 10px;
            font-size: 16px;
            cursor: pointer;
            background: #ff7a18;
            color: white;
            transition: all 0.2s ease;
        }
        button:hover {
            transform: scale(1.05);
            background: #ff9a44;
        }
        .volume {
            margin-top: 20px;
        }
        input[type=range] {
            width: 200px;
        }
        .response {
            margin-top: 20px;
            font-size: 14px;
            color: #aaa;
        }
        @font-face {
            font-family: local-7-digit;
            src: local(digital-7.mono.ttf) format('truetype');
        }
        #output {
            font-family: 'local-7-digit';
            font-size: 40px;
            color: #00ff00;
            background: black;
            padding: 10px;
            display: inline-block;
        }
    </style>
</head>
<body>
    <h1>🎵 Pioneer VSX-527</h1>
    
    <div>
        <div>Volume: <p id="output">{{volume}}</p></div>
    </div>
    <div class="container">
        <form method="post">
            
            <div>
                <h2> Power </h2>
                <button name="cmd" value="PO">Power ON</button>
                <button name="cmd" value="PF">Power OFF</button>
            </div>
            <div>
                <h2> Volume </h2>
                <button name="cmd" value="VU">🔊 Volume +</button>
                <button name="cmd" value="VD">🔉 Volume -</button>
                <button name="cmd" value="MO">Mute</button>
                <button name="cmd" value="MF">Unmute</button> <br>
                <input type="text" name="vol" value="0">
            </div>
            <div>
                <h2> Input select </h2>
                <button name="cmd" value="49FN">Game</button>
                <button name="cmd" value="38FN">Netradio</button>
                <button name="cmd" value="44FN">Mediaserver</button> <br>
                
                <button name="cmd" value="495FN">Favorite</button>
                <button name="cmd" value="17FN">Ipod/USB</button>
                <button name="cmd" value="05FN">TV</button> <br>
                
                <button name="cmd" value="01FN">CD</button>
                <button name="cmd" value="02FN">Tuner</button>
                <button name="cmd" value="33FN">Adapter</button> <br>
                
                <button name="cmd" value="25FN">BD</button>
                <button name="cmd" value="04FN">DVD</button>
                <button name="cmd" value="06FN">SAT/CBL</button> <br>
                
                <button name="cmd" value="15FN">DVR/BDR</button>
                <button name="cmd" value="10FN">Video</button> <br>
                
                <button name="cmd" value="FU">Next input</button>
                
            </div>
            <div class="volume">
                <input type="text" name="cmd" placeholder="Custom command">
                <button type="submit">Send</button>
            </div>
        </form>

        {% if response %}
            <div class="response">
                Response: {{ response }}
            </div>
        {% endif %}
    </div>
</body>
</html>
"""

def send_command(command):
    try:
        tn = telnetlib.Telnet(HOST, PORT)
        tn.write((command + "\r").encode('ascii'))
        response = tn.read_until(b"\r", timeout=TIMEOUT)
        tn.close()
        return response.decode('ascii', errors='ignore')
    except Exception as e:
        return str(e)

def send_iterate_command(command, j):
    try:
        tn = telnetlib.Telnet(HOST, PORT)
        for i in range(j):
            tn.write((command + "\r").encode('ascii'))
        response = tn.read_until(b"\r", timeout=TIMEOUT)
        tn.close()
        return response.decode('ascii', errors='ignore')
    except Exception as e:
        return str(e)

def get_status(arg):
    if arg == "VOL":
        vol = send_command("?V")
        vol = int((int(vol[3:6])-1)/2)
        return vol
    elif arg == "input":
        return send_command("?FN")
    else:
        return None

@app.route("/", methods=["GET", "POST"])
def index():
    response = ""
    if request.method == "POST":
        cmd = request.form.get("cmd")
        if cmd:
            response = send_command(cmd)
        vol = int(request.form.get("vol"))
        if vol > 0:
            response = send_iterate_command("VU", vol)
        if vol < 0:
            response = send_iterate_command("VD", (0-vol))
    return render_template_string(HTML, response=response, volume=get_status("VOL"))



if __name__ == "__main__":
    app.run(ssl_context='adhoc', host="0.0.0.0", port=5000, debug=True,)
