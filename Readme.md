# Mood Journal

A full-stack web application to help users log, track, and reflect on their moods over time.  
The app includes a **frontend interface**, a **backend API**, and **integrations** with Supabase and design prototypes.  

---

## 📂 Project Structure


---

## 🚀 Features

- **Mood Tracking**: Log your daily mood and reflections.
- **Visualization**: View historical trends over time.
- **User-Friendly UI**: Clean, minimal frontend interface.
- **API-Driven**: Flask backend for storing and retrieving journal entries.
- **Cloud Integration**: Supabase schema for scalable hosting.
- **Pitch Deck**: Ready-to-share presentation for stakeholders.

---

## 🛠️ Tech Stack

- **Frontend**: HTML5, CSS3, JavaScript  
- **Backend**: Python, Flask  
- **Database**: PostgreSQL (Supabase-ready schema)  
- **Integrations**: Supabase, MGX design prototypes  

---

## 📦 Setup & Installation

### 1. Clone the Repository
```bash
cloone https://github.com/ameja101/Mood-Journal-AI-Powered-Emotion-Tracker.git
cd backend
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
psql -U your_user -d your_db -f db_setup.sql
python app.py
3. Frontend Setup

Simply open frontend/index.html in your browser or serve it locally.

🔑 Environment Variables

Create a .env file in the root directory with:

FLASK_APP=app.py
FLASK_ENV=development
DATABASE_URL=postgresql://user:password@localhost:5432/mood_journal
SECRET_KEY=your_secret_key

📜 Roadmap

 Add authentication (OAuth/Email login)

 Mood analytics dashboard

 Mobile-first responsive design

 Integration with AI-based sentiment analysis

🤝 Contributing

Contributions are welcome!

Fork the repo

Create a new branch (git checkout -b feature-branch)

Commit changes (git commit -m 'Add feature')

Push to branch (git push origin feature-branch)

Open a Pull Request

📝 License

This project is licensed under the MIT License.
Feel free to use, modify, and distribute as per the license terms.

📧 Contact

For questions or feedback, reach out at your.email@example.com
.


---

Would you like me to also add **badges** (GitHub stars, license, tech stack) to make it look more 
