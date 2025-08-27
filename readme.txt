# MRTBot – Singapore Community Members Locator

**Project Purpose:**  
MRTBot is a WhatsApp bot that helps community members discover who is nearby based on Singapore MRT stations. Users can send the name of a station (or mention it in a sentence), and the bot will return members located at or near that station, including stations within 1–2 stops on the MRT network. This encourages connections and networking among community members.

---

## Features

- Detects MRT station names **anywhere in a message** (e.g., "Hi, I’m at Chinatown MRT").  
- Identifies **nearby stations**, including intersections between MRT lines.  
- Lists **members at those stations** along with their bios.  
- Friendly and engaging messages to encourage community interaction.  

---

## Dependencies

- Python 3.x  
- Flask  
- pandas  
- networkx  
- Twilio (for WhatsApp messaging)

Install dependencies using:

```bash
pip3 install -r requirements.txt


##Running the Bot Locally

##Start the Flask server

python3 app.py


##By default, it runs on port 5001.

##You should see: Running on http://127.0.0.1:5001


##Start ngrok to expose your local server

ngrok http 5001


##Copy the HTTPS URL provided by ngrok. This is your public webhook URL.

##Configuring Twilio WhatsApp

##Log in to your Twilio Console and go to the WhatsApp sandbox.

##Set the Webhook URL for incoming messages to:

https://<your-ngrok-id>.ngrok-free.app/whatsapp-webhook


Save changes and connect your personal WhatsApp to the sandbox.

