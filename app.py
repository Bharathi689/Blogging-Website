from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from datetime import datetime
import os
import uuid

app = Flask(__name__)
app.config['SECRET_KEY'] = 'blogosphere-secret-key-2024'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///blog.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = os.path.join('static', 'uploads')
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB

ALLOWED_IMAGE = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
ALLOWED_VIDEO = {'mp4', 'webm', 'ogg', 'mov'}
ALLOWED_AUDIO = {'mp3', 'wav', 'ogg', 'aac', 'm4a'}

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please login to access the dashboard.'

# ─── Models ────────────────────────────────────────────────────────────────────

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    bio = db.Column(db.Text, default='')
    avatar = db.Column(db.String(200), default='')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    posts = db.relationship('Post', backref='author', lazy=True, cascade='all, delete-orphan')
    comments = db.relationship('Comment', backref='author', lazy=True, cascade='all, delete-orphan')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    post_type = db.Column(db.String(20), default='text')  # text, video, audio, image
    media_url = db.Column(db.String(500), default='')
    thumbnail = db.Column(db.String(500), default='')
    tags = db.Column(db.String(300), default='')
    views = db.Column(db.Integer, default=0)
    likes = db.Column(db.Integer, default=0)
    published = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    comments = db.relationship('Comment', backref='post', lazy=True, cascade='all, delete-orphan')

    def tag_list(self):
        return [t.strip() for t in self.tags.split(',') if t.strip()] if self.tags else []


class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    post_id = db.Column(db.Integer, db.ForeignKey('post.id'), nullable=False)


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# ─── Helpers ───────────────────────────────────────────────────────────────────

def allowed_file(filename, allowed):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed

def save_file(file, subfolder, allowed_extensions):
    if file and allowed_file(file.filename, allowed_extensions):
        ext = file.filename.rsplit('.', 1)[1].lower()
        filename = f"{uuid.uuid4().hex}.{ext}"
        path = os.path.join(app.config['UPLOAD_FOLDER'], subfolder, filename)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        file.save(path)
        return f"uploads/{subfolder}/{filename}"
    return None


# ─── Routes ────────────────────────────────────────────────────────────────────

@app.route('/')
def index():
    posts = Post.query.filter_by(published=True).order_by(Post.created_at.desc()).limit(6).all()
    return render_template('index.html', posts=posts)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        if User.query.filter_by(username=username).first():
            flash('Username already taken.', 'error')
            return redirect(url_for('register'))
        if User.query.filter_by(email=email).first():
            flash('Email already registered.', 'error')
            return redirect(url_for('register'))
        user = User(username=username, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        flash('Account created! Please log in.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            login_user(user, remember=True)
            flash(f'Welcome back, {user.username}!', 'success')
            return redirect(url_for('dashboard'))
        flash('Invalid username or password.', 'error')
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    my_posts = Post.query.filter_by(user_id=current_user.id).order_by(Post.created_at.desc()).all()
    total_views = sum(p.views for p in my_posts)
    total_likes = sum(p.likes for p in my_posts)
    total_comments = Comment.query.join(Post).filter(Post.user_id == current_user.id).count()
    stats = {
        'total_posts': len(my_posts),
        'total_views': total_views,
        'total_likes': total_likes,
        'total_comments': total_comments,
        'text_posts': sum(1 for p in my_posts if p.post_type == 'text'),
        'video_posts': sum(1 for p in my_posts if p.post_type == 'video'),
        'audio_posts': sum(1 for p in my_posts if p.post_type == 'audio'),
        'image_posts': sum(1 for p in my_posts if p.post_type == 'image'),
    }
    return render_template('dashboard.html', posts=my_posts, stats=stats)

@app.route('/post/create', methods=['GET', 'POST'])
@login_required
def create_post():
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        content = request.form.get('content', '').strip()
        post_type = request.form.get('post_type', 'text')
        tags = request.form.get('tags', '')
        published = request.form.get('published') == 'on'
        media_url = ''
        thumbnail = ''

        if post_type == 'video' and 'video_file' in request.files:
            saved = save_file(request.files['video_file'], 'videos', ALLOWED_VIDEO)
            if saved: media_url = saved

        if post_type == 'audio' and 'audio_file' in request.files:
            saved = save_file(request.files['audio_file'], 'audios', ALLOWED_AUDIO)
            if saved: media_url = saved

        if post_type == 'image' and 'image_file' in request.files:
            saved = save_file(request.files['image_file'], 'images', ALLOWED_IMAGE)
            if saved: media_url = saved

        if 'thumbnail' in request.files:
            saved = save_file(request.files['thumbnail'], 'images', ALLOWED_IMAGE)
            if saved: thumbnail = saved

        post = Post(
            title=title, content=content, post_type=post_type,
            media_url=media_url, thumbnail=thumbnail, tags=tags,
            published=published, user_id=current_user.id
        )
        db.session.add(post)
        db.session.commit()
        flash('Post published successfully!', 'success')
        return redirect(url_for('view_post', post_id=post.id))

    return render_template('create_post.html')

@app.route('/post/<int:post_id>')
def view_post(post_id):
    post = Post.query.get_or_404(post_id)
    post.views += 1
    db.session.commit()
    comments = Comment.query.filter_by(post_id=post_id).order_by(Comment.created_at.desc()).all()
    return render_template('view_post.html', post=post, comments=comments)

@app.route('/post/<int:post_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_post(post_id):
    post = Post.query.get_or_404(post_id)
    if post.user_id != current_user.id:
        flash('Unauthorized.', 'error')
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        post.title = request.form.get('title', '').strip()
        post.content = request.form.get('content', '').strip()
        post.tags = request.form.get('tags', '')
        post.published = request.form.get('published') == 'on'
        post.updated_at = datetime.utcnow()
        db.session.commit()
        flash('Post updated!', 'success')
        return redirect(url_for('view_post', post_id=post.id))
    return render_template('create_post.html', post=post)

@app.route('/post/<int:post_id>/delete', methods=['POST'])
@login_required
def delete_post(post_id):
    post = Post.query.get_or_404(post_id)
    if post.user_id != current_user.id:
        flash('Unauthorized.', 'error')
        return redirect(url_for('dashboard'))
    db.session.delete(post)
    db.session.commit()
    flash('Post deleted.', 'info')
    return redirect(url_for('dashboard'))

@app.route('/post/<int:post_id>/like', methods=['POST'])
def like_post(post_id):
    post = Post.query.get_or_404(post_id)
    post.likes += 1
    db.session.commit()
    return jsonify({'likes': post.likes})

@app.route('/post/<int:post_id>/comment', methods=['POST'])
@login_required
def add_comment(post_id):
    content = request.form.get('content', '').strip()
    if content:
        comment = Comment(content=content, user_id=current_user.id, post_id=post_id)
        db.session.add(comment)
        db.session.commit()
        flash('Comment added!', 'success')
    return redirect(url_for('view_post', post_id=post_id))

@app.route('/comment/<int:comment_id>/delete', methods=['POST'])
@login_required
def delete_comment(comment_id):
    comment = Comment.query.get_or_404(comment_id)
    post_id = comment.post_id
    if comment.user_id != current_user.id:
        flash('Unauthorized.', 'error')
        return redirect(url_for('view_post', post_id=post_id))
    db.session.delete(comment)
    db.session.commit()
    flash('Comment deleted.', 'info')
    return redirect(url_for('view_post', post_id=post_id))

@app.route('/explore')
def explore():
    post_type = request.args.get('type', 'all')
    search = request.args.get('q', '')
    query = Post.query.filter_by(published=True)
    if post_type != 'all':
        query = query.filter_by(post_type=post_type)
    if search:
        query = query.filter(Post.title.contains(search) | Post.content.contains(search))
    posts = query.order_by(Post.created_at.desc()).all()
    return render_template('explore.html', posts=posts, post_type=post_type, search=search)

@app.route('/profile/<username>')
def profile(username):
    user = User.query.filter_by(username=username).first_or_404()
    posts = Post.query.filter_by(user_id=user.id, published=True).order_by(Post.created_at.desc()).all()
    return render_template('profile.html', user=user, posts=posts)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        # Create demo user if none exists
        if not User.query.first():
            demo = User(username='demo', email='demo@blog.com', bio='Welcome to Blogosphere!')
            demo.set_password('demo123')
            db.session.add(demo)
            db.session.commit()
            print("✅ Demo user created: username=demo, password=demo123")
    print("🚀 Blogosphere running at http://127.0.0.1:5000")
    app.run(debug=True)
