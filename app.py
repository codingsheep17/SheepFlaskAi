# IMPORTING ALL OF THE IMPORTANT MODULES 
from flask import Flask, render_template, redirect, request, url_for, session
from werkzeug.security import generate_password_hash, check_password_hash
import os
from dotenv import load_dotenv
import requests
import mysql.connector
from openai import OpenAI

# LOADING ENV FILE TO KEEP THE IMPORTANT INFO PROTECTED 
load_dotenv()

# CREATING THE FLASK APP 
app = Flask(__name__)

# ADDING THE IMPORTANT STUFF RELATED TO THE LINKINGS! 
app.secret_key = os.getenv("SECRET_KEY")
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SECURE=False,   # True only with HTTPS
    SESSION_PERMANENT = False      # makes session temporary
)

# DATABASE RELATED STUFF! 
db_host = os.getenv("DB_HOST_NAME")
db_user = os.getenv("DB_USER_NAME")
db_password = os.getenv("DB_PASSWORD")
db_name = os.getenv("DB_NAME")

#adding all the routes on which we will work for real!!

@app.route("/", methods=["POST", "GET"])
def login():
    session.permanent = False
    if request.method == "POST":
        email_login = request.form.get('email')
        password_login = request.form.get('password')
        connection = mysql.connector.connect(
            host=db_host,
            user=db_user,
            password=db_password,
            database=db_name
        )
        cursor = connection.cursor()
        cursor.execute("SELECT * FROM user_logs WHERE email = %s", (email_login,))
        user = cursor.fetchone()
        if not user:
            cursor.close()
            connection.close()
            return render_template("login.html", error="No User Found, SignUp")
        elif not check_password_hash(user[3], password_login):
            cursor.close()
            connection.close()
            return render_template("login.html", error="Wrong Password")
        else:
            session["user_id"] = user[0]
            session["user_name"] = user[1]
            cursor.close()
            connection.close()
            return redirect(url_for("home"))
    return render_template("login.html")
    
@app.route("/signup", methods=["POST", "GET"])
def signup():
    if request.method == "POST":
        user_name = request.form.get('username')
        email_signup = request.form.get('email')
        password_signup = request.form.get('password')
        hashed_pass = generate_password_hash(password_signup ,method='pbkdf2:sha256' , salt_length=10)
        connection = mysql.connector.connect(
            host=db_host,
            user=db_user,
            password=db_password,
            database=db_name
        )
        cursor = connection.cursor()
        cursor.execute("SELECT id FROM user_logs WHERE email = %s", (email_signup,))
        if cursor.fetchone():
            cursor.close()
            connection.close()
            return render_template("signup.html", error_signup="User is already registered, Login")
        cursor.execute(
            "INSERT INTO user_logs (username, email, password) VALUES (%s, %s, %s)",
            (user_name, email_signup, hashed_pass)
        )
        connection.commit()
        cursor.close()
        connection.close()
        return redirect(url_for("login"))
    return render_template("signup.html")

@app.route("/home", methods=["GET", "POST"])
def home():
    if "user_id" not in session:
        return redirect(url_for("login"))

    user_id = session.get("user_id")

    # -------------------------------
    # POST → AI (chat with prompt)
    # -------------------------------
    if request.method == "POST":
        ai_command_by_user = request.form.get("prompt")
        if ai_command_by_user:
            running_choice = "ai"

            # ✅ Use OpenAI client with OpenRouter
            client = OpenAI(
                base_url="https://openrouter.ai/api/v1",
                api_key=os.getenv("AI_API_KEY")  # keep it in .env
            )

            # ✅ Free models rotation
            free_models = [
                "deepseek/deepseek-chat-v3-0324:free",
                "qwen/qwen-2-72b-instruct:free",
                "google/gemma-2-9b-it:free",
                "mistralai/mistral-7b-instruct:free"
            ]

            response_ai = None
            for model in free_models:
                try:
                    completion = client.chat.completions.create(
                        extra_headers={
                            "HTTP-Referer": "http://127.0.0.1:5000/home",  # change if deployed
                            "X-Title": "Sheep AI",  # site title for rankings
                        },
                        model=model,
                        messages=[{"role": "user", "content": ai_command_by_user}]
                    )
                    response_ai = completion.choices[0].message.content
                    print(f"✅ Success with model: {model}")
                    break
                except Exception as e:
                    print(f"⚠️ Model {model} failed: {e}")
                    continue

            if not response_ai:
                response_ai = "❌ All free models are rate-limited. Please retry later."

            return render_template(
                "home.html",
                current_choice=running_choice,
                response=response_ai,
                user_prompt=ai_command_by_user
            )

    # -------------------------------
    # GET → news / weather / crypto / ai
    # -------------------------------
    if request.method == "GET":
        choice_home = request.args.get("service")
        country_code = "pk"

        if choice_home == "news":
            api_key = os.getenv("NEW_API_KEY")
            api_url = f"https://gnews.io/api/v4/top-headlines?country={country_code}&apikey={api_key}"
            data_fetch = requests.get(api_url)
            data = data_fetch.json()
            articles = data.get("articles", [])

            connection = mysql.connector.connect(
                host=db_host, user=db_user, password=db_password, database=db_name
            )
            cursor = connection.cursor()
            for i, item in enumerate(articles[:5]):
                source = item["source"]["name"]
                title = item["title"]
                cursor.execute(
                    "INSERT INTO news_history (user_id, source, title) VALUES (%s, %s, %s)",
                    (user_id, source, title)
                )
            connection.commit()
            cursor.close()
            connection.close()

            return render_template("home.html", current_choice="news", news_list=articles)

        elif choice_home == "weather":
            response = requests.get("http://ip-api.com/json/")
            location_data = response.json()
            lat, lon, city_name = location_data["lat"], location_data["lon"], location_data["city"]

            weather_api_key = os.getenv("WEATHER_API_KEY")
            weather_api_url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={weather_api_key}&units=metric"
            data_fetching = requests.get(weather_api_url)
            data = data_fetching.json()
            temp = data["main"]["temp"]
            feels_like = data["main"]["feels_like"]

            if temp >= 45:
                final_temp = "Extremely Hot (Stay hydrated)"
            elif temp > 35:
                final_temp = "Very Hot (Limit outdoor activity)"
            elif temp > 30:
                final_temp = "Hot (Sunblock recommended)"
            elif temp > 25:
                final_temp = "Warm (Pleasant but sunny)"
            elif temp > 15:
                final_temp = "Mild (Comfortable weather)"
            elif temp > 5:
                final_temp = "Cool (Light jacket weather)"
            elif temp > 0:
                final_temp = "Cold (Bundle up)"
            elif temp > -10:
                final_temp = "Very Cold (Limit exposure)"
            else:
                final_temp = "Freezing (Dangerously cold)"

            connection = mysql.connector.connect(
                host=db_host, user=db_user, password=db_password, database=db_name
            )
            cursor = connection.cursor()
            cursor.execute(
                "INSERT INTO weather_history (user_id, temperature, feels_like, weather_condition) VALUES (%s, %s, %s, %s)",
                (user_id, temp, feels_like, final_temp)
            )
            connection.commit()
            cursor.close()
            connection.close()

            return render_template(
                "home.html",
                current_choice="weather",
                weather_country=city_name,
                weather=data,
                weather_condition=final_temp
            )

        elif choice_home == "crypto":
            api_key = os.getenv("CRYPTO_API_KEY")
            api_url = f"https://rest.coincap.io/v3/assets?apiKey={api_key}"
            data_req = requests.get(api_url)
            data_sim = data_req.json()
            data = data_sim["data"]

            connection = mysql.connector.connect(
                host=db_host, user=db_user, password=db_password, database=db_name
            )
            cursor = connection.cursor()
            for coin in data[:5]:
                cursor.execute(
                    """INSERT INTO crypto_history (user_id, coin_name, 
                    symbol, price, day_volume, market_cap, change_24_hr) 
                    VALUES (%s, %s, %s, %s, %s, %s, %s )""",
                    (user_id,
                     coin["name"],
                     coin["symbol"],
                     coin["priceUsd"],
                     coin["volumeUsd24Hr"],
                     coin["marketCapUsd"],
                     coin["changePercent24Hr"])
                )
            connection.commit()
            cursor.close()
            connection.close()

            return render_template("home.html", current_choice="crypto", crypto_list=data)

        elif choice_home == "ai":
            # GET → just show AI chat box, no response yet
            return render_template("home.html", current_choice="ai")

    # -------------------------------
    # Fallback → render default home
    # -------------------------------
    return render_template("home.html")

@app.route("/about")
def about():
    if "user_id" not in session:   # check session
        return redirect(url_for("login"))
    return render_template("about.html")
    
@app.route("/history", methods=["GET"])
def history():
    if "user_id" not in session:   # check session
        return redirect(url_for("login"))
    user_id = session.get("user_id")
    if request.method == "GET":
        app_choice = request.args.get("category")
        if app_choice == "news":
            history_choice = "news"
            connection = mysql.connector.connect(
                host=db_host,
                user=db_user,
                password=db_password,
                database=db_name
            )
            cursor = connection.cursor()
            cursor.execute("SELECT source, title, news_at FROM news_history WHERE user_id = %s ORDER BY news_at DESC LIMIT 5",(user_id,))
            news_all_history = cursor.fetchall()
            return render_template("history.html", history_choice=history_choice, newshistory=news_all_history)
        elif app_choice == "weather":
            history_choice = "weather"
            connection = mysql.connector.connect(
                host=db_host,
                user=db_user,
                password=db_password,
                database=db_name
            )
            cursor = connection.cursor()
            cursor.execute("SELECT temperature, feels_like, weather_condition, weather_at FROM weather_history WHERE user_id = %s ORDER BY weather_at DESC LIMIT 5",(user_id,))
            weather_all_history = cursor.fetchall()
            return render_template("history.html", history_choice=history_choice, weatherhistory=weather_all_history)
        elif app_choice == "crypto":
            history_choice = "crypto"
            connection = mysql.connector.connect(
                host=db_host,
                user=db_user,
                password=db_password,
                database=db_name
            )
            cursor = connection.cursor()
            cursor.execute("SELECT coin_name, symbol, price, day_volume, market_cap, change_24_hr, crypto_at FROM crypto_history WHERE user_id = %s ORDER BY crypto_at DESC LIMIT 5",(user_id,))
            crypto_all_history = cursor.fetchall()
            return render_template("history.html", history_choice=history_choice, cryptohistory=crypto_all_history)
        else:
            history_choice = "Not Available Right Now"
        return render_template("history.html", history_choice=history_choice)
    return render_template("history.html")

@app.route("/logout")
def logout():
    if "user_id" not in session:   # check session
        return redirect(url_for("login"))
    else:
        session.clear()   # clears all session data
        return redirect(url_for('login'))

    
if __name__ == "__main__":
    app.run(debug=True)