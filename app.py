
import streamlit as st
import os
from ai_engine import CreativeChecker, PLATFORM_SPECS
from styles import apply_styles
from PIL import Image
import tempfile

st.set_page_config(
    page_title="AI Creative Double Checker",
    page_icon="🎨",
    layout="wide",
    initial_sidebar_state="expanded"
)

apply_styles()

def check_password():
    """Returns True if the user had the correct password."""

    def password_entered():
        """Checks whether a password entered by the user is correct."""
        if st.session_state["password"] == os.getenv("APP_PASSWORD", "DoubleCheck2026"):
            st.session_state["password_correct"] = True
            del st.session_state["password"]  # don't store password
        else:
            st.session_state["password_correct"] = False

    if "password_correct" not in st.session_state:
        # First run, show input for password.
        st.markdown("<div style='max-width: 400px; margin: 100px auto;'>", unsafe_allow_html=True)
        st.text_input(
            "Password", type="password", on_change=password_entered, key="password"
        )
        if "password_correct" in st.session_state:
            st.error("😕 Password incorrect")
        st.markdown("</div>", unsafe_allow_html=True)
        return False
    elif not st.session_state["password_correct"]:
        # Password didn't match, show input again.
        st.markdown("<div style='max-width: 400px; margin: 100px auto;'>", unsafe_allow_html=True)
        st.text_input(
            "Password", type="password", on_change=password_entered, key="password"
        )
        st.error("😕 Password incorrect")
        st.markdown("</div>", unsafe_allow_html=True)
        return False
    else:
        # Password correct.
        return True

def main():
    if not check_password():
        st.stop()
    
    st.title("🎨 AI Creative Double Checker")
    st.markdown("### 広告制作物の品質・媒体規定チェックを数秒で完了")

    with st.sidebar:
        st.header("Settings")
        platform = st.selectbox("配信プラットフォームを選択", list(PLATFORM_SPECS.keys()))
        st.info(f"Selected: {platform}")
        
        st.divider()
        st.markdown("#### チェック項目")
        st.markdown("- [x] 20. 画像サイズ照合")
        st.markdown("- [x] 21. 解像度・ぼやけ")
        st.markdown("- [x] 22. テキスト量 (20%以内)")
        st.markdown("- [x] 23. ロゴ配置")
        st.markdown("- [x] 24. 見切れ・品質管理")

    uploaded_file = st.file_uploader("クリエイティブをアップロード (JPG/PNG)", type=['jpg', 'jpeg', 'png'])

    if uploaded_file is not None:
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.image(uploaded_file, caption="Uploaded Image", use_container_width=True)
            
        with col2:
            st.subheader("AI Analysis Result")
            
            with st.status("Analyzing with Gemini AI...", expanded=True) as status:
                # Save temp file
                with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as tmp:
                    tmp.write(uploaded_file.getvalue())
                    tmp_path = tmp.name
                
                checker = CreativeChecker()
                analysis = checker.analyze_image(tmp_path, platform)
                os.remove(tmp_path)
                status.update(label="Analysis Complete!", state="complete", expanded=False)

            # Display results
            st.markdown(f"**判定結果:** {analysis['quality_comment']}")
            
            # Metric row
            m1, m2, m3 = st.columns(3)
            
            size_style = "status-pass" if analysis['size_valid'] else "status-warning"
            m1.markdown(f"<div class='result-card'>解像度スコア<br><span class='status-pass'>{analysis['resolution_score']}%</span></div>", unsafe_allow_html=True)
            m2.markdown(f"<div class='result-card'>テキスト占有率<br><span class='status-pass'>{analysis['text_ratio_percent']}%</span></div>", unsafe_allow_html=True)
            m3.markdown(f"<div class='result-card'>画像サイズ<br><span class='{size_style}'>{analysis['actual_size']}</span></div>", unsafe_allow_html=True)

            st.divider()
            
            # Detailed checks
            st.markdown("#### 詳細チェックフィードバック")
            
            for issue in analysis['specific_issues']:
                st.error(f"⚠️ {issue}")
            
            if analysis['logo_check'] == 'pass':
                st.success("✅ ロゴ配置: 良好")
            elif analysis['logo_check'] == 'warning':
                st.warning("⚠️ ロゴ配置: 端に寄りすぎている可能性があります")
            else:
                st.error("❌ ロゴ配置: クリアではありません")
                
            if analysis['size_valid']:
                st.success(f"✅ 媒体規定サイズ一致: {analysis['actual_size']}")
            else:
                st.warning(f"⚠️ 非標準サイズ: {analysis['actual_size']} (プラットフォーム規定を確認してください)")

    else:
        st.markdown("""
        <div class="upload-section">
            <h2>ここに画像をドラッグ＆ドロップ</h2>
            <p>または「Browse files」ボタンから選択してください</p>
        </div>
        """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
