A Flask-based web application that brings together multiple features in one platform:
- 📰 **News** – Fetches top headlines using GNews API  
- 🌦 **Weather** – Displays live weather data using OpenWeather API  
- 💰 **Crypto** – Shows live cryptocurrency market data using CoinCap API  
- 🤖 **AI Chat** – Talk to an AI using OpenRouter models (free + paid options)  
- 📜 **History** – Saves News, Weather, and Crypto usage in MySQL for each logged-in user  

---

## ✨ Features
- User authentication (Login / Signup with hashed passwords 🔐)  
- Maroon + Yellow themed UI with custom CSS 🎨  
- Session management (Flask sessions)  
- Database persistence (MySQL)  
- API integrations (News, Weather, Crypto, AI)  
- History tracking with categorized tables  

---

## 🛠️ Tech Stack
- **Backend:** Flask (Python)  
- **Frontend:** HTML, CSS (custom styled) + Jinja2 templating  
- **Database:** MySQL  
- **APIs Used:**  
  - [GNews API](https://gnews.io/) – Top Headlines  
  - [OpenWeather API](https://openweathermap.org/) – Weather Data  
  - [CoinCap API](https://coincap.io/) – Crypto Market Data  
  - [OpenRouter](https://openrouter.ai/) – AI Chat Models  

---

## ⚙️ Installation & Setup
1. Clone this repository:
   ```bash
   git clone https://github.com/<your-username>/<your-repo>.git
   cd <your-repo>

python -m venv venv
source venv/bin/activate   # On Linux/Mac
venv\Scripts\activate      # On Windows
Install dependencies:

pip install -r requirements.txt
Create a .env file in the root with:

env
Copy code
DB_HOST_NAME="your_host"
DB_USER_NAME="your_user"
DB_PASSWORD="your_password"
DB_NAME="your_db"
SECRET_KEY="your_secret"
NEWS_API_KEY="your_gnews_api"
WEATHER_API_KEY="your_openweather_api"
CRYPTO_API_KEY="your_coincap_api"
AI_API_KEY="your_openrouter_api"



flask run
http://127.0.0.1:5000
📊 Database Setup
Run the following MySQL queries:


------------------------
CREATE DATABASE sheep_ai;

USE sheep_ai;

CREATE TABLE user_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(100),
    email VARCHAR(100) UNIQUE,
    password VARCHAR(255)
);

CREATE TABLE news_history (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    source VARCHAR(255),
    title TEXT,
    news_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE weather_history (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    temperature FLOAT,
    feels_like FLOAT,
    weather_condition VARCHAR(255),
    weather_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE crypto_history (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    coin_name VARCHAR(100),
    symbol VARCHAR(20),
    price DOUBLE,
    day_volume DOUBLE,
    market_cap DOUBLE,
    change_24_hr FLOAT,
    crypto_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
