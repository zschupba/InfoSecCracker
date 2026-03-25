from flask import Flask, render_template, request, session, redirect, url_for
import time

app = Flask(__name__)
app.secret_key = "dev_secret_key"  

# Configuration
USER_DB = {"admin": "123"}
MAX_ATTEMPTS = 5        # Amount of attempts before lockout
LOCKOUT_DURATION = 300  # Lockout after x number of attempts
AUTH_DELAY = 1          # Time delay after each password attemp

@app.route('/', methods=['GET', 'POST'])
def login():
    # Initialize session state
    if 'failures' not in session:
        session['failures'] = 0
    
    # 1. Check Lockout Status
    if 'lockout_until' in session:
        remaining = session['lockout_until'] - time.time()
        if remaining > 0:
            return f"<h1>Locked Out</h1><p>Try again in {int(remaining)} seconds.</p>"
        else:
            session.pop('lockout_until')
            session['failures'] = 0

    error = None
    if request.method == 'POST':
        # 2. Enforce 1-second delay
        time.sleep(AUTH_DELAY)
        
        username = request.form.get('username')
        password = request.form.get('password')

        # 3. Validate Credentials
        if username in USER_DB and USER_DB[username] == password:
            session['failures'] = 0
            return "<h1>Success!</h1><p>You are logged in.</p><a href='/'>Logout</a>"
        
        # 4. Handle Failure
        session['failures'] += 1
        if session['failures'] >= MAX_ATTEMPTS:
            session['lockout_until'] = time.time() + LOCKOUT_DURATION
            return "Too many failed attempts. Locked for 5 minutes."
        
        error = f"Invalid login. Attempt {session['failures']} of {MAX_ATTEMPTS}."

    return render_template('login.html', error=error)

if __name__ == '__main__':
    app.run(debug=True)
