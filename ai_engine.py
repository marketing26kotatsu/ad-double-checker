
import os
import google.generativeai as genai
from PIL import Image
import json
from dotenv import load_dotenv

load_dotenv()

# Configure Gemini
api_key = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=api_key)

# Platform specs
PLATFORM_SPECS = {
    "Google (GDN)": {
        "aspect_ratios": ["1:1", "1.91:1", "4:5"],
        "common_sizes": [(300, 250), (728, 90), (160, 600), (320, 50), (300, 600), (1200, 628)],
        "max_filesize_kb": 150
    },
    "Meta (FB/IG)": {
        "aspect_ratios": ["1:1", "1.91:1", "9:16", "4:5"],
        "common_sizes": [(1080, 1080), (1200, 628), (1080, 1920)],
        "max_filesize_kb": 30720
    },
    "LINE": {
        "aspect_ratios": ["1:1", "1.91:1", "16:9"],
        "common_sizes": [(1200, 628), (1080, 1080)],
        "max_filesize_kb": 5120
    },
    "Yahoo (YDA)": {
        "aspect_ratios": ["1:1", "1.91:1"],
        "common_sizes": [(300, 250), (1200, 628), (600, 600), (320, 50)],
        "max_filesize_kb": 3072
    }
}

class CreativeChecker:
    def __init__(self):
        self.model = genai.GenerativeModel('gemini-1.5-flash')

    def analyze_image(self, image_path, platform):
        img = Image.open(image_path)
        width, height = img.size
        
        prompt = f"""
        You are an expert Ad Creative Quality Assurance AI. 
        Analyze the attached image based on the following professional double-check standards:
        
        1. Resolution & Sharpness: Is the image blurry, pixelated, or low-quality?
        2. Text Ratio: Describe the percentage of the image area covered by text. Estimate if it's within 20%.
        3. Logo Placement: Is the brand logo clearly visible? Is it placed in a dangerous area (too close to edges)?
        4. Visual Artifacts: Are there any unintended crops, cuts, or missing information at the edges?
        
        Output the result in JSON format only with the following keys:
        - resolution_score (0-100)
        - text_ratio_percent (estimate)
        - logo_check (pass/fail/warning)
        - quality_comment (brief summary in Japanese)
        - specific_issues (list of any detected issues in Japanese)
        
        The image will be used for '{platform}'.
        """
        
        response = self.model.generate_content([prompt, img])
        
        # Parse JSON from response
        try:
            # Simple cleanup for potential markdown blocks
            text = response.text.replace('```json', '').replace('```', '').strip()
            result = json.loads(text)
        except:
            result = {
                "resolution_score": 0,
                "text_ratio_percent": 0,
                "logo_check": "error",
                "quality_comment": "AI解析中にエラーが発生しました。",
                "specific_issues": ["JSON解析エラー"]
            }
            
        # Physical checks
        specs = PLATFORM_SPECS.get(platform, {})
        result['actual_size'] = f"{width}x{height}"
        result['size_valid'] = self._check_size(width, height, specs)
        
        return result

    def _check_size(self, w, h, specs):
        # Very simple ratio check (allowing minor deviations)
        ratio = w / h
        for spec_size in specs.get('common_sizes', []):
            if w == spec_size[0] and h == spec_size[1]:
                return True
        return False
