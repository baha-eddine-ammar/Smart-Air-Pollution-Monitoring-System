from flask import Flask, render_template, jsonify
from collections import deque
from datetime import datetime
import threading, random, time, sqlite3, os

app = Flask(__name__)
storage = deque(maxlen=1000)
lock = threading.Lock()

DB = 'data.db'
def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('CREATE TABLE IF NOT EXISTS samples(time TEXT, co2 REAL, pm25 REAL, voc REAL)')
    conn.commit()
    conn.close()
init_db()

def sensor_simulator():
    while True:
        sample = {'time': datetime.utcnow().isoformat()+'Z',
                  'co2': 400 + random.random()*200,
                  'pm25': random.random()*50,
                  'voc': 0.2 + random.random()*1.0}
        with lock:
            storage.append(sample)
        conn = sqlite3.connect(DB)
        c = conn.cursor()
        c.execute('INSERT INTO samples VALUES (?,?,?,?)', (sample['time'], sample['co2'], sample['pm25'], sample['voc']))
        conn.commit(); conn.close()
        time.sleep(5)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/data')
def data():
    with lock:
        return jsonify(list(storage))

if __name__ == '__main__':
    t = threading.Thread(target=sensor_simulator, daemon=True); t.start()
    app.run(host='0.0.0.0', port=5001, debug=True)
