import streamlit as st
import requests
import base64
import urllib.parse
from datetime import datetime

# Custom CSS for better UI
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .post-card {
        background-color: #f8f9fa;
        border-radius: 10px;
        padding: 1rem;
        margin: 1rem 0;
        border: 1px solid #e9ecef;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .user-info {
        color: #6c757d;
        font-size: 0.9rem;
        margin-bottom: 0.5rem;
    }
    .caption-text {
        font-style: italic;
        color: #495057;
        margin: 0.5rem 0;
    }
    .delete-btn {
        background-color: #dc3545;
        color: white;
        border: none;
        border-radius: 5px;
        padding: 0.3rem 0.6rem;
        cursor: pointer;
        float: right;
    }
    .upload-section {
        background-color: #e3f2fd;
        padding: 2rem;
        border-radius: 10px;
        margin: 1rem 0;
    }
    .login-section {
        background-color: #f3e5f5;
        padding: 2rem;
        border-radius: 10px;
        margin: 1rem 0;
    }
    .success-msg {
        background-color: #d4edda;
        color: #155724;
        padding: 0.75rem;
        border-radius: 5px;
        border: 1px solid #c3e6cb;
        margin: 0.5rem 0;
    }
    .error-msg {
        background-color: #f8d7da;
        color: #721c24;
        padding: 0.75rem;
        border-radius: 5px;
        border: 1px solid #f5c6cb;
        margin: 0.5rem 0;
    }
    .info-msg {
        background-color: #d1ecf1;
        color: #0c5460;
        padding: 0.75rem;
        border-radius: 5px;
        border: 1px solid #bee5eb;
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)

st.set_page_config(
    page_title="📸 SocialShare - Share Your Moments",
    page_icon="📸",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'token' not in st.session_state:
    st.session_state.token = None
if 'user' not in st.session_state:
    st.session_state.user = None


def get_headers():
    """Get authorization headers with token"""
    if st.session_state.token:
        return {"Authorization": f"Bearer {st.session_state.token}"}
    return {}


def login_page():
    st.markdown('<div class="main-header">🚀 Welcome to SocialShare</div>', unsafe_allow_html=True)
    st.markdown('<div class="login-section">', unsafe_allow_html=True)

    st.subheader("👤 Sign In to Your Account")

    # Create a form for better UX
    with st.form("login_form"):
        email = st.text_input("📧 Email Address", placeholder="Enter your email")
        password = st.text_input("🔒 Password", type="password", placeholder="Enter your password")

        # Create two columns for buttons
        col1, col2, col3 = st.columns([1, 1, 2])

        with col1:
            login_submitted = st.form_submit_button("🔑 Login", type="primary", use_container_width=True)

        with col2:
            signup_submitted = st.form_submit_button("📝 Sign Up", use_container_width=True)

        if login_submitted and email and password:
            with st.spinner("🔐 Authenticating..."):
                # Login using FastAPI Users JWT endpoint
                login_data = {"username": email, "password": password}
                response = requests.post("http://127.0.0.1:8001/auth/jwt/login", data=login_data)

                if response.status_code == 200:
                    token_data = response.json()
                    st.session_state.token = token_data["access_token"]

                    # Get user info
                    user_response = requests.get("http://127.0.0.1:8001/users/me", headers=get_headers())
                    if user_response.status_code == 200:
                        st.session_state.user = user_response.json()
                        st.markdown('<div class="success-msg">✅ Login successful! Redirecting...</div>', unsafe_allow_html=True)
                        st.rerun()
                    else:
                        st.markdown('<div class="error-msg">❌ Failed to get user information</div>', unsafe_allow_html=True)
                else:
                    st.markdown('<div class="error-msg">❌ Invalid email or password!</div>', unsafe_allow_html=True)

        elif signup_submitted and email and password:
            with st.spinner("📝 Creating account..."):
                # Register using FastAPI Users
                signup_data = {"email": email, "password": password}
                response = requests.post("http://127.0.0.1:8001/auth/register", json=signup_data)

                if response.status_code == 201:
                    st.markdown('<div class="success-msg">🎉 Account created successfully! You can now login.</div>', unsafe_allow_html=True)
                else:
                    error_detail = response.json().get("detail", "Registration failed")
                    st.markdown(f'<div class="error-msg">❌ Registration failed: {error_detail}</div>', unsafe_allow_html=True)

    if not (email and password):
        st.markdown('<div class="info-msg">💡 Please enter your email and password above</div>', unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)


def upload_page():
    st.markdown('<div class="main-header">📸 Share Your Moment</div>', unsafe_allow_html=True)
    st.markdown('<div class="upload-section">', unsafe_allow_html=True)

    st.subheader("🎨 Create a New Post")

    # File upload section
    uploaded_file = st.file_uploader(
        "📁 Choose your media file",
        type=['png', 'jpg', 'jpeg', 'mp4', 'avi', 'mov', 'mkv', 'webm'],
        help="Supported formats: Images (PNG, JPG, JPEG) and Videos (MP4, AVI, MOV, MKV, WebM)"
    )

    if uploaded_file:
        # Show file preview
        file_type = uploaded_file.type.split('/')[0]
        if file_type == 'image':
            st.image(uploaded_file, caption="📷 Preview", width=300)
        else:
            st.video(uploaded_file)
            st.info("🎥 Video preview - actual upload will be optimized")

    # Caption input
    caption = st.text_area(
        "💭 Add a caption",
        placeholder="What's on your mind? Share your thoughts...",
        height=100,
        max_chars=500
    )

    # Character count
    if caption:
        st.caption(f"📊 {len(caption)}/500 characters")

    # Upload button
    if uploaded_file:
        if st.button("🚀 Share Post", type="primary", use_container_width=True):
            with st.spinner("⏳ Uploading your content..."):
                progress_bar = st.progress(0)
                progress_bar.progress(25)

                files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
                data = {"caption": caption}
                progress_bar.progress(50)

                response = requests.post("http://127.0.0.1:8001/upload", files=files, data=data, headers=get_headers())
                progress_bar.progress(75)

                if response.status_code == 200:
                    progress_bar.progress(100)
                    st.markdown('<div class="success-msg">🎉 Post shared successfully!</div>', unsafe_allow_html=True)
                    st.balloons()
                    st.rerun()
                else:
                    progress_bar.progress(100)
                    st.markdown('<div class="error-msg">❌ Upload failed! Please try again.</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="info-msg">📤 Please select a file to upload</div>', unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)


def encode_text_for_overlay(text):
    """Encode text for ImageKit overlay - base64 then URL encode"""
    if not text:
        return ""
    # Base64 encode the text
    base64_text = base64.b64encode(text.encode('utf-8')).decode('utf-8')
    # URL encode the result
    return urllib.parse.quote(base64_text)


def create_transformed_url(original_url, transformation_params, caption=None):
    if caption:
        encoded_caption = encode_text_for_overlay(caption)
        # Add text overlay at bottom with semi-transparent background
        text_overlay = f"l-text,ie-{encoded_caption},ly-N20,lx-20,fs-100,co-white,bg-000000A0,l-end"
        transformation_params = text_overlay

    if not transformation_params:
        return original_url

    parts = original_url.split("/")

    imagekit_id = parts[3]
    file_path = "/".join(parts[4:])
    base_url = "/".join(parts[:4])
    return f"{base_url}/tr:{transformation_params}/{file_path}"


def feed_page():
    st.markdown('<div class="main-header">🏠 Community Feed</div>', unsafe_allow_html=True)

    with st.spinner("📡 Loading posts..."):
        response = requests.get("http://127.0.0.1:8001/feed", headers=get_headers())

    if response.status_code == 200:
        posts = response.json()["posts"]

        if not posts:
            st.markdown("""
            <div style="text-align: center; padding: 3rem; background-color: #f8f9fa; border-radius: 10px; margin: 2rem 0;">
                <h3>📭 No posts yet!</h3>
                <p>Be the first to share something amazing with the community.</p>
                <p>Use the sidebar to navigate to the upload section.</p>
            </div>
            """, unsafe_allow_html=True)
            return

        st.subheader(f"📄 Showing {len(posts)} post{'s' if len(posts) != 1 else ''}")

        for post in posts:
            # Post card container
            st.markdown('<div class="post-card">', unsafe_allow_html=True)

            # Header with user info and actions
            col1, col2 = st.columns([4, 1])

            with col1:
                # Format the date nicely with error handling
                try:
                    # Handle different datetime formats
                    date_str = post['created_at']
                    if date_str.endswith('Z'):
                        date_str = date_str[:-1] + '+00:00'
                    elif len(date_str) == 19:  # Missing microseconds
                        date_str += '.000000+00:00'
                    elif '+' not in date_str and 'Z' not in date_str:
                        date_str += '+00:00'

                    created_date = datetime.fromisoformat(date_str).strftime("%B %d, %Y at %I:%M %p")
                except (ValueError, TypeError):
                    # Fallback to simple date format
                    created_date = post['created_at'][:10] if len(post['created_at']) > 10 else post['created_at']

                st.markdown(f"**👤 {post['email']}** • 📅 {created_date}")

            with col2:
                if post.get('is_owner', False):
                    if st.button("🗑️ Delete", key=f"delete_{post['id']}", help="Delete this post"):
                        with st.spinner("🗑️ Deleting post..."):
                            delete_response = requests.delete(f"http://127.0.0.1:8001/posts/{post['id']}", headers=get_headers())
                            if delete_response.status_code == 200:
                                st.markdown('<div class="success-msg">✅ Post deleted successfully!</div>', unsafe_allow_html=True)
                                st.rerun()
                            else:
                                st.markdown('<div class="error-msg">❌ Failed to delete post</div>', unsafe_allow_html=True)

            # Media content
            caption = post.get('caption', '')
            if post['file_type'] == 'image':
                st.markdown("🖼️ **Image Post**")
                uniform_url = create_transformed_url(post['url'], "", caption)
                st.image(uniform_url, width=400, caption=f"📝 {caption}" if caption else None)
            else:
                st.markdown("🎥 **Video Post**")
                uniform_video_url = create_transformed_url(post['url'], "w-400,h-250,cm-pad_resize,bg-blurred")
                st.video(uniform_video_url)
                if caption:
                    st.markdown(f'<div class="caption-text">💭 "{caption}"</div>', unsafe_allow_html=True)

            # File info
            st.caption(f"📁 File: {post['file_name']} • 🏷️ Type: {post['file_type'].title()}")

            st.markdown('</div>', unsafe_allow_html=True)

    else:
        st.markdown('<div class="error-msg">❌ Failed to load feed. Please check your connection and try again.</div>', unsafe_allow_html=True)


# Main app logic
if st.session_state.user is None:
    login_page()
else:
    # Enhanced sidebar navigation
    with st.sidebar:
        st.title("📱 SocialShare")
        st.markdown("---")

        # User info section
        st.markdown(f"**👋 Welcome back!**")
        st.markdown(f"**📧 {st.session_state.user['email']}**")
        st.markdown("---")

        # Navigation menu
        st.subheader("🧭 Navigation")
        page = st.radio(
            "Choose a section:",
            ["🏠 Community Feed", "📸 Share Content"],
            label_visibility="collapsed"
        )

        st.markdown("---")

        # Quick stats
        st.subheader("📊 Quick Stats")
        try:
            feed_response = requests.get("http://127.0.0.1:8001/feed", headers=get_headers())
            if feed_response.status_code == 200:
                total_posts = len(feed_response.json()["posts"])
                st.metric("Total Posts", total_posts)
        except:
            st.metric("Status", "Online ✅")

        st.markdown("---")

        # Logout section
        if st.button("🚪 Logout", type="secondary", use_container_width=True):
            st.session_state.user = None
            st.session_state.token = None
            st.rerun()

        # Footer
        st.markdown("---")
        st.caption("Built with ❤️ using FastAPI & Streamlit")

    # Main content area
    if page == "🏠 Community Feed":
        feed_page()
    else:  # "📸 Share Content"
        upload_page()
