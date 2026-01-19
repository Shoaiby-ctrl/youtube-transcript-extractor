import os
from flask import Flask, render_template, request, jsonify
from youtube_transcript_api import YouTubeTranscriptApi
import google.generativeai as genai
from dotenv import load_dotenv

# 1. Setup
load_dotenv()
app = Flask(__name__)

# Configure Gemini
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

def get_video_id(url):
    if "v=" in url:
        return url.split("v=")[1].split("&")[0]
    elif "youtu.be/" in url:
        return url.split("youtu.be/")[1].split("?")[0]
    return None

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/get_transcript', methods=['POST'])
def get_transcript():
    try:
        data = request.get_json()
        video_url = data.get('url')
        video_id = get_video_id(video_url)
        
        if not video_id:
            return jsonify({"error": "Invalid YouTube URL"}), 400
            
        print(f"Fetching transcript for ID: {video_id}...")

        ytt = YouTubeTranscriptApi() 
        transcript_obj = None

        # --- STEP 1: GET THE MENU (The List) ---
        try:
            # We fetch the list of available languages
            transcript_list = ytt.list(video_id)
            
            # Helper function to safely get language code
            def get_lang_code(t):
                # for treating as object
                if hasattr(t, 'language_code'): return t.language_code
                # for treating as dictionary
                if isinstance(t, dict) and 'language_code' in t: return t['language_code']
                return 'unknown'

            # --- STEP 2: PICK THE BEST LANGUAGE ---
            # Priority: English -> Hindi -> First Available (Portuguese, etc.)
            
            # A. Search for English
            for t in transcript_list:
                if get_lang_code(t) == 'en':
                    transcript_obj = t
                    print("Selected: English")
                    break
            
            # B. If no English, search for Hindi/Urdu
            if not transcript_obj:
                for t in transcript_list:
                    code = get_lang_code(t)
                    if code in ['hi', 'ur']:
                        transcript_obj = t
                        print(f"Selected: {code}")
                        break
            
            # C. If neither, take the FIRST available (e.g., Portuguese)
            if not transcript_obj:
                # Loop and take the first one
                for t in transcript_list:
                    transcript_obj = t
                    print(f"Selected Fallback: {get_lang_code(t)}")
                    break
            print(transcript_obj)    
            
            if not transcript_obj:
                 return jsonify({"error": "No transcripts available for this video."}), 404

            # --- STEP 3: TRANSLATE TO ENGLISH ---
            # This turns Portuguese/Japanese/Hindi into English for the AI
            
            # Check if it's an object with .translate() or a dict
            if hasattr(transcript_obj, 'translate'):
                try:
                    if transcript_obj.language_code != 'en' and transcript_obj.is_translatable:
                        print("Translating to English...")
                        transcript_obj = transcript_obj.translate('en')
                except Exception as e:
                    print(f"Translation warning: {e}")

            # --- STEP 4: DOWNLOAD CONTENT ---
            # If it's an object, we use .fetch(). If it's a dict, it might not support fetch directly?
            # Assuming it's an object because ytt.list() usually returns objects.
            
            # for treating as object
            if hasattr(transcript_obj, 'fetch'):
                transcript_data = transcript_obj.fetch()
            else:
                # for treating as dictionary
                # If it's a Dictionary, we can't call .fetch() on it easily.
                # We fall back to the generic fetch with specific language
                code = get_lang_code(transcript_obj)
                transcript_data = ytt.fetch(video_id, languages=[code])

        except Exception as e:
            # 🚨 EMERGENCY FALLBACK 🚨
            # If the complex logic above fails, just ask for ALL languages.
            print(f"Complex logic failed ({e}). Trying simple fetch for all languages...")
            # We list common codes to try and catch whatever is there
            transcript_data = ytt.fetch(video_id, languages=['en', 'hi', 'pt', 'ja', 'es', 'fr', 'de', 'it', 'ko', 'ru', 'id'])

        # --- STEP 5: PROCESS TEXT (Handle Object vs Dict) ---
        full_text_parts = []
        
        # Handle hidden .snippets list
        iterator = transcript_data
        if hasattr(transcript_data, 'snippets'):
             iterator = transcript_data.snippets
        
        for entry in iterator:
            if hasattr(entry, 'text'):
                full_text_parts.append(entry.text)
            elif isinstance(entry, dict) and 'text' in entry:
                full_text_parts.append(entry['text'])
            else:
                full_text_parts.append(str(entry))

        full_text = " ".join(full_text_parts)
        
        if not full_text:
             return jsonify({"error": "Transcript was empty."}), 400

        print(f"Success! Length: {len(full_text)}")
        return jsonify({"status": "success", "transcript": full_text})

    except Exception as e:
        print(f"Final Error: {e}")
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)