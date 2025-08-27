# app.py
from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse
import pandas as pd
import networkx as nx

# -----------------------
# Load CSV
# -----------------------
data = pd.read_csv("mrt_members.csv", encoding='utf-8-sig')
data.columns = data.columns.str.strip()  # remove extra spaces

station_map = {}
for _, row in data.iterrows():
    name = row["Female Asian Name"]
    stations_raw = str(row["MRT + Name"])
    
    bio_raw = row.get("Bio", "")
    if pd.isna(bio_raw):
        bio = ""
    else:
        bio_raw = str(bio_raw)
        if "–" in bio_raw:
            bio = bio_raw.split("–", 1)[1].strip().strip('“”"')
        else:
            bio = bio_raw.strip()

    stations = [s.strip() for s in stations_raw.split('/')]
    for st in stations:
        key_lower = st.lower()  # normalize key
        if key_lower not in station_map:
            station_map[key_lower] = []
        station_map[key_lower].append((name, st, bio))

# -----------------------
# Full MRT + LRT network
# -----------------------
mrt_lines = {
    "North-South Line (NSL)": [
        "Jurong East MRT", "Bukit Batok MRT", "Bukit Gombak MRT", "Choa Chu Kang MRT", "Yew Tee MRT",
        "Kranji MRT", "Marsiling MRT", "Woodlands MRT", "Admiralty MRT", "Sembawang MRT", "Canberra MRT",
        "Yishun MRT", "Khatib MRT", "Yio Chu Kang MRT", "Ang Mo Kio MRT", "Bishan MRT", "Braddell MRT",
        "Toa Payoh MRT", "Novena MRT", "Newton MRT", "Orchard MRT", "Somerset MRT", "Dhoby Ghaut MRT",
        "City Hall MRT", "Raffles Place MRT", "Marina Bay MRT", "Marina South Pier MRT"
    ],
    "East-West Line (EWL)": [
        "Tuas Link MRT", "Tuas West Road MRT", "Tuas Crescent MRT", "Gul Circle MRT", "Joo Koon MRT",
        "Pioneer MRT", "Boon Lay MRT", "Lakeside MRT", "Chinese Garden MRT", "Jurong East MRT",
        "Clementi MRT", "Dover MRT", "Buona Vista MRT", "Commonwealth MRT", "Queenstown MRT",
        "Redhill MRT", "Tiong Bahru MRT", "Outram Park MRT", "Tanjong Pagar MRT", "Raffles Place MRT",
        "City Hall MRT", "Bugis MRT", "Lavender MRT", "Kallang MRT", "Aljunied MRT", "Paya Lebar MRT",
        "Eunos MRT", "Kembangan MRT", "Bedok MRT", "Tanah Merah MRT", "Simei MRT", "Tampines MRT",
        "Upper Changi MRT", "Changi Airport MRT"
    ],
    "North-East Line (NEL)": [
        "HarbourFront MRT", "Outram Park MRT", "Chinatown MRT", "Clarke Quay MRT", "Dhoby Ghaut MRT",
        "Little India MRT", "Farrer Park MRT", "Boon Keng MRT", "Potong Pasir MRT", "Woodleigh MRT",
        "Serangoon MRT", "Kovan MRT", "Hougang MRT", "Buangkok MRT", "Sengkang MRT", "Punggol MRT"
    ],
    "Circle Line (CCL)": [
        "Dhoby Ghaut MRT", "Bras Basah MRT", "Esplanade MRT", "Promenade MRT", "Nicoll Highway MRT",
        "Stadium MRT", "Mountbatten MRT", "Dakota MRT", "Paya Lebar MRT", "MacPherson MRT", "Serangoon MRT",
        "Lorong Chuan MRT", "Bishan MRT", "Marymount MRT", "Caldecott MRT", "Botanic Gardens MRT",
        "Farrer Road MRT", "Holland Village MRT", "Buona Vista MRT", "one-north MRT", "Kent Ridge MRT",
        "Haw Par Villa MRT", "Pasir Panjang MRT", "Labrador Park MRT", "Telok Blangah MRT",
        "HarbourFront MRT"
    ],
    "Downtown Line (DTL)": [
        "Bukit Panjang MRT", "Cashew MRT", "Hillview MRT", "Beauty World MRT", "King Albert Park MRT",
        "Sixth Avenue MRT", "Tan Kah Kee MRT", "Botanic Gardens MRT", "Stevens MRT", "Newton MRT",
        "Little India MRT", "Rochor MRT", "Bugis MRT", "Promenade MRT", "Bayfront MRT", "Downtown MRT",
        "Telok Ayer MRT", "Chinatown MRT", "Fort Canning MRT"
    ]
    # Add other lines if needed
}

# -----------------------
# Build MRT graph
# -----------------------
G = nx.Graph()
for line_stations in mrt_lines.values():
    for i in range(len(line_stations) - 1):
        G.add_edge(line_stations[i], line_stations[i+1])

# -----------------------
# Function to get nearby stations
# -----------------------
def nearby_stations_graph(station, steps=2):
    return {s for s, d in nx.single_source_shortest_path_length(G, station, cutoff=steps).items() if s != station}

# -----------------------
# Flask app
# -----------------------
app = Flask(__name__)

@app.route("/whatsapp-webhook", methods=["POST"])
def whatsapp_webhook():
    incoming_msg = request.form.get("Body", "").strip()
    resp = MessagingResponse()
    reply = resp.message()

    incoming_lower = incoming_msg.lower()
    station_found = None

    # Match any station name inside the message
    for st in G.nodes:
        st_name_only = st.lower().replace(" mrt", "")
        if st_name_only in incoming_lower or st.lower() in incoming_lower:
            station_found = st
            break

    if station_found:
        stations_to_check = {station_found} | nearby_stations_graph(station_found, steps=2)
        members_nearby = []
        for st in stations_to_check:
            members_nearby.extend(station_map.get(st.lower(), []))

        if members_nearby:
            reply_text = f"Hey! Looks like you’re at {station_found} 😊\n"
            reply_text += "I’ve found some amazing members nearby\n\n"
            for m in members_nearby:
                bio_text = m[2] if m[2] else "A member of our community. Say hi! 💌"
                reply_text += f"- {m[0]} ({m[1]}) – {bio_text}\n"
            reply_text += "Why not reach out and say hi? 👋"
        else:
            reply_text = (
                "Looks like no one is nearby at the moment 😅\n"
                "But don’t worry, you can still join our community and meet new friends soon! 💌"
            )
    else:
        reply_text = (
            "I couldn’t find that MRT station in my list 🙈\n"
            "Try sending a valid station name (e.g. Dhoby Ghaut MRT) so we can find members nearby!"
        )

    reply.body(reply_text)
    return str(resp)

# -----------------------
# Run Flask
# -----------------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=True)



