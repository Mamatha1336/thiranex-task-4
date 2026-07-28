from flask import Flask, render_template, request, redirect, session, url_for
import pymysql

app = Flask(__name__)
app.secret_key = "secret123"

db = pymysql.connect(
    host="localhost",
    user="root",
    password="root",
    database="blog_platform"
)

@app.route('/')
def home():
    cur = db.cursor()
    cur.execute("""
        SELECT posts.id,title,content,username
        FROM posts
        JOIN users ON posts.user_id=users.id
        ORDER BY posts.id DESC
    """)
    posts = cur.fetchall()
    return render_template('dashboard.html', posts=posts)

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        cur = db.cursor()
        cur.execute(
            "INSERT INTO users(username,password) VALUES(%s,%s)",
            (username,password)
        )
        db.commit()

        return redirect('/login')

    return render_template('register.html')

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        cur = db.cursor()
        cur.execute(
            "SELECT * FROM users WHERE username=%s AND password=%s",
            (username,password)
        )

        user = cur.fetchone()

        if user:
            session['user_id'] = user[0]
            session['username'] = user[1]
            return redirect('/')

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

@app.route('/create', methods=['GET','POST'])
def create():
    if 'user_id' not in session:
        return redirect('/login')

    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']

        cur = db.cursor()
        cur.execute(
            "INSERT INTO posts(title,content,user_id) VALUES(%s,%s,%s)",
            (title,content,session['user_id'])
        )
        db.commit()

        return redirect('/')

    return render_template('create_post.html')

@app.route('/post/<int:id>', methods=['GET','POST'])
def post(id):

    cur = db.cursor()

    if request.method == 'POST':
        comment = request.form['comment']

        cur.execute(
            "INSERT INTO comments(comment,user_id,post_id) VALUES(%s,%s,%s)",
            (comment,session['user_id'],id)
        )
        db.commit()

    cur.execute("""
        SELECT posts.id,title,content,username
        FROM posts
        JOIN users ON posts.user_id=users.id
        WHERE posts.id=%s
    """,(id,))

    post = cur.fetchone()

    cur.execute("""
        SELECT comment,username
        FROM comments
        JOIN users ON comments.user_id=users.id
        WHERE post_id=%s
    """,(id,))

    comments = cur.fetchall()

    return render_template(
        'post.html',
        post=post,
        comments=comments
    )

@app.route('/delete/<int:id>')
def delete(id):
    cur = db.cursor()
    cur.execute(
        "DELETE FROM posts WHERE id=%s",
        (id,)
    )
    db.commit()
    return redirect('/')

if __name__ == '__main__':
    app.run(debug=True)
