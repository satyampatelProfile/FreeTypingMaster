import tkinter as tk
from tkinter import ttk, messagebox
import random

# Import local modules
from settings import settings_manager
from database import get_history, get_statistics, log_test_result, create_local_user, get_all_users
from lessons import ENGLISH_LESSONS, HINDI_LESSONS, NUMERIC_LESSONS, STENO_LESSONS
from layouts import map_key
from widgets.sidebar import SidebarFrame
from widgets.typing_arena import TypingArenaFrame

# Colors matching OpenSource Typing Tutor sea-blue premium style
BG_MAIN = "#f1f5f9"        # Light slate
BG_CARD = "#ffffff"        # Pure white
FG_MAIN = "#0f172a"        # Dark slate
ACCENT_BLUE = "#0f3d59"    # Sea Blue
ACCENT_GREEN = "#10b981"   # Emerald

def update_theme_globals():
    global BG_MAIN, BG_CARD, FG_MAIN, ACCENT_BLUE, ACCENT_GREEN
    theme = settings_manager.get("theme")
    if theme == "dark":
        BG_MAIN = "#0f172a"        # Deep Slate
        BG_CARD = "#1e293b"        # Soft dark slate
        FG_MAIN = "#cbd5e1"        # Soft light grey text
        ACCENT_BLUE = "#38bdf8"    # Soft blue
        ACCENT_GREEN = "#34d399"   # Soft green
    else:
        BG_MAIN = "#f1f5f9"        # Light slate
        BG_CARD = "#ffffff"        # Pure white
        FG_MAIN = "#0f172a"        # Dark slate
        ACCENT_BLUE = "#0f3d59"    # Sea Blue
        ACCENT_GREEN = "#10b981"   # Emerald


class TypingApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("OpenSource Typing Tutor")
        self.geometry("1200x800")
        self.minsize(1024, 700)
        try:
            self.state('zoomed')
        except Exception:
            pass
                
        # Bind Fullscreen toggles
        self.bind("<F11>", self.toggle_fullscreen)
        self.bind("<Escape>", self.exit_fullscreen)
        
        # Initialize dynamic theme colors
        update_theme_globals()
        
        # Configure window theme colors
        self.configure(bg=BG_MAIN)
        
        # State variables
        self.current_view = "welcome"
        self.current_user = "Guest"
        self.is_online = False
        self.active_test_arena = None
        self.auth_server = None
        
        # Build Grid structure
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        
        # 1. Navigation Sidebar
        self.sidebar = SidebarFrame(self, self.on_view_change, self.current_view, self.current_user, self.is_online)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        
        # 2. Main Content Frame
        self.content_frame = tk.Frame(self, bg=BG_MAIN, padx=20, pady=20)
        self.content_frame.grid(row=0, column=1, sticky="nsew")
        self.content_frame.grid_rowconfigure(0, weight=1)
        self.content_frame.grid_columnconfigure(0, weight=1)
        
        self.filtered_exams = []
        self.exam_database = {
            "SSC CGL DEST (English)": {
                "speed": 27.0, "accuracy": 93.0, "duration": 15, "layout": "English",
                "rules": {"highlight": False, "backspace": "allowed", "scroll": "manual"},
                "desc": "Mimics SSC CGL DEST. Highlight: Disabled, Backspace: Allowed.",
                "text": "The civil service in a democratic country serves as the backbone of administrative policy execution. Officers are expected to maintain strict neutrality and integrity in performing public duties. Over the past decade, technological integration has transformed service delivery, enabling digital citizen services."
            },
            "SSC CHSL LDC/JSA (English)": {
                "speed": 35.0, "accuracy": 93.0, "duration": 10, "layout": "English",
                "rules": {"highlight": False, "backspace": "allowed", "scroll": "manual"},
                "desc": "Replicates SSC CHSL LDC/JSA English typing test. 35 WPM / 93% accuracy.",
                "text": "India is a union of states comprising twenty-eight states and eight union territories. Each state possesses its own legislative assembly and executive branch modeled on the parliamentary system of the central government. The judicial administration is presided over by the Supreme Court of India."
            },
            "SSC CHSL LDC/JSA (Hindi)": {
                "speed": 30.0, "accuracy": 90.0, "duration": 10, "layout": "Hindi (Remington GAIL)",
                "rules": {"highlight": False, "backspace": "allowed", "scroll": "manual"},
                "desc": "Replicates SSC CHSL LDC/JSA Hindi typing test. 30 WPM / 90% accuracy.",
                "text": "हिंदी भारत की राजभाषा है और देश के विभिन्न राज्यों में इसका व्यापक रूप से उपयोग किया जाता है। सरकारी नौकरियों में लिपिकीय पदों के लिए हिंदी टाइपिंग में प्रवीणता आवश्यक है। टाइपिंग परीक्षा में सफल होने के लिए अभ्यर्थियों को कीबोर्ड लेआउट पर अच्छा नियंत्रण और निरंतर अभ्यास करना चाहिए।"
            },
            "RRB NTPC Typing Test (English)": {
                "speed": 30.0, "accuracy": 95.0, "duration": 10, "layout": "English",
                "rules": {"highlight": False, "backspace": "allowed", "scroll": "manual"},
                "desc": "Mimics RRB NTPC English. Speed: 30 WPM, Max 5% errors.",
                "text": "The Indian Railways is one of the largest rail networks in the world, managed by the Ministry of Railways. It operates thousands of passenger and freight trains daily, connecting remote corners of the country. Modernization efforts include the deployment of semi-high-speed trains."
            },
            "RRB NTPC Typing Test (Hindi)": {
                "speed": 25.0, "accuracy": 95.0, "duration": 10, "layout": "Hindi (Remington GAIL)",
                "rules": {"highlight": False, "backspace": "allowed", "scroll": "manual"},
                "desc": "Mimics RRB NTPC Hindi. Speed: 25 WPM, Max 5% errors.",
                "text": "भारतीय रेलवे देश की जीवन रेखा मानी जाती है जो प्रतिदिन लाखों यात्रियों को उनके गंतव्य तक पहुंचाती है। रेलवे भर्ती बोर्ड विभिन्न श्रेणियों में कर्मचारियों की भर्ती के लिए प्रतियोगी परीक्षाओं का आयोजन करता है। हिंदी टाइपिंग परीक्षा पास करने के लिए अभ्यर्थियों को गति बनाए रखनी होती है।"
            },
            "UP Police SI / ASI (Hindi)": {
                "speed": 25.0, "accuracy": 85.0, "duration": 15, "layout": "Hindi (Remington GAIL)",
                "rules": {"highlight": False, "backspace": "count_only", "scroll": "auto"},
                "desc": "UP Police SI / ASI Hindi typing exam. Speed: 25 WPM, Accuracy: 85.0%.",
                "text": "उत्तर प्रदेश पुलिस विभाग में सहायक उपनिरीक्षक और उपनिरीक्षक पदों के लिए हिंदी टाइपिंग परीक्षा एक महत्वपूर्ण चरण है। अभ्यर्थियों को परीक्षा कक्ष में शांत मन से टाइपिंग करनी चाहिए। परीक्षा में न्यूनतम पच्चीस शब्द प्रति मिनट की गति के साथ कम से कम पचासी प्रतिशत शुद्धता आवश्यक है।"
            },
            "UP Police Computer Operator (Hindi)": {
                "speed": 25.0, "accuracy": 85.0, "duration": 15, "layout": "Hindi (Remington GAIL)",
                "rules": {"highlight": False, "backspace": "count_only", "scroll": "auto"},
                "desc": "UP Police Computer Operator Hindi typing exam. Speed: 25 WPM, Accuracy: 85.0%.",
                "text": "उत्तर प्रदेश पुलिस कंप्यूटर ऑपरेटर परीक्षा में कंप्यूटर दक्षता और टाइपिंग कौशल का परीक्षण किया जाता है। हिंदी टाइपिंग के लिए रेमिंगटन गेल कीबोर्ड लेआउट का उपयोग किया जाता है। अभ्यर्थियों को परीक्षा में गति के साथ-साथ त्रुटियों को कम करने पर विशेष ध्यान देना चाहिए।"
            },
            "MP CPCT Typing Test (English)": {
                "speed": 30.0, "accuracy": 50.0, "duration": 15, "layout": "English",
                "rules": {"highlight": True, "backspace": "allowed", "scroll": "auto"},
                "desc": "MP CPCT English typing test. Speed: 30 WPM minimum. Highlight: Enabled.",
                "text": "Computer proficiency certification test is an essential requirement for government services in Madhya Pradesh. The exam assesses candidates on keyboard skills, internet applications, and general computer hardware awareness. Scoring higher speeds in typing tests provides better opportunities."
            },
            "MP CPCT Typing Test (Hindi)": {
                "speed": 20.0, "accuracy": 50.0, "duration": 15, "layout": "Hindi (Remington GAIL)",
                "rules": {"highlight": True, "backspace": "allowed", "scroll": "auto"},
                "desc": "MP CPCT Hindi typing test. Speed: 20 WPM minimum. Highlight: Enabled.",
                "text": "मध्य प्रदेश कंप्यूटर दक्षता प्रमाणीकरण परीक्षा के तहत हिंदी टाइपिंग का अत्यधिक महत्व है। इस परीक्षा में पास होने के लिए न्यूनतम बीस शब्द प्रति मिनट की गति आवश्यक है। परीक्षा में कंप्यूटर स्क्रीन पर शब्दों को हाइलाइट किया जाता है जिससे अभ्यर्थियों को टाइप करने में आसानी होती है।"
            },
            "Rajasthan High Court LDC (English)": {
                "speed": 30.0, "accuracy": 90.0, "duration": 10, "layout": "English",
                "rules": {"highlight": False, "backspace": "blocked", "scroll": "manual"},
                "desc": "Rajasthan High Court LDC English. Backspace: Blocked. Highlight: Disabled.",
                "text": "In the High Court of Judicature for Rajasthan, it is hereby ordered that the writ petition is allowed. The respondent authorities are commanded to reconsider the representation of the petitioner in accordance with the prevailing service rules and circulars within a period of three months."
            },
            "Rajasthan High Court LDC (Hindi)": {
                "speed": 30.0, "accuracy": 90.0, "duration": 10, "layout": "Hindi (Krutidev)",
                "rules": {"highlight": False, "backspace": "blocked", "scroll": "manual"},
                "desc": "Rajasthan High Court LDC Hindi. Backspace: Blocked. Layout: Krutidev.",
                "text": "राजस्थान उच्च न्यायालय लिपिकीय वर्ग परीक्षा में हिंदी टाइपिंग का विशेष प्रावधान है। इस परीक्षा में बैकस्पेस की पूर्णतः मनाही होती है, अर्थात एक बार दबाई गई कुंजी को सुधारा नहीं जा सकता। इसलिए अभ्यर्थियों को अत्यधिक सावधानी और शुद्धता के साथ टाइप करने का अभ्यास करना चाहिए।"
            },
            "Allahabad High Court RO / ARO (English)": {
                "speed": 25.0, "accuracy": 90.0, "duration": 20, "layout": "English",
                "rules": {"highlight": False, "backspace": "allowed", "scroll": "manual"},
                "desc": "Allahabad High Court RO/ARO Test. Speed: 25 WPM. Scroll: Manual.",
                "text": "The petitioner has preferred this writ petition under Article 226 of the Constitution of India challenging the impugned order of termination. It is contended that the inquiry was conducted in violation of principles of natural justice without providing opportunity of cross-examination."
            },
            "Patna High Court Assistant (English)": {
                "speed": 40.0, "accuracy": 90.0, "duration": 10, "layout": "English",
                "rules": {"highlight": False, "backspace": "allowed", "scroll": "manual"},
                "desc": "Patna High Court Assistant Typing. Target: 40 WPM. Scroll: Manual.",
                "text": "The administration of justice in the Patna High Court is regulated by the Patna High Court Rules. High Court assistants must possess exemplary computer efficiency to draft petitions, catalog judicial records, and manage list cases. Accuracy and swiftness in document formatting are critical."
            },
            "Delhi Police HCM Typing Test (English)": {
                "speed": 30.0, "accuracy": 95.0, "duration": 10, "layout": "English",
                "rules": {"highlight": False, "backspace": "allowed", "scroll": "manual"},
                "desc": "Delhi Police Head Constable Ministerial English Typing. Target: 30 WPM / 95% accuracy.",
                "text": "The Delhi Police is the premier law enforcement agency for the National Capital Territory of Delhi. Head Constables in the ministerial cadre handle administrative documentation, files processing, and general correspondence. The selection process evaluates keyboard performance under pressure."
            },
            "KVS Junior Secretariat Assistant (English)": {
                "speed": 35.0, "accuracy": 90.0, "duration": 10, "layout": "English",
                "rules": {"highlight": False, "backspace": "allowed", "scroll": "manual"},
                "desc": "KVS JSA English Typing. Target: 35 WPM / 90% accuracy.",
                "text": "Kendriya Vidyalaya Sangathan operates a system of central government schools under the Ministry of Education. Junior Secretariat Assistants manage school budgets, staff service records, and official communications. The typing test ensures candidates can handle administrative work."
            },
            "KVS Junior Secretariat Assistant (Hindi)": {
                "speed": 30.0, "accuracy": 90.0, "duration": 10, "layout": "Hindi (Remington GAIL)",
                "rules": {"highlight": False, "backspace": "allowed", "scroll": "manual"},
                "desc": "KVS JSA Hindi Typing. Target: 30 WPM / 90% accuracy.",
                "text": "केंद्रीय विद्यालय संगठन में कनिष्ठ सचिवालय सहायक के पद पर चयन के लिए हिंदी टाइपिंग परीक्षा आयोजित की जाती है। इस परीक्षा में अभ्यर्थियों को न्यूनतम तीस शब्द प्रति मिनट की गति प्राप्त करनी होती है। सरकारी पत्राचार और दैनिक प्रशासनिक कार्यों में हिंदी टाइपिंग की बड़ी भूमिका होती है।"
            },
            "NVS Junior Secretariat Assistant (English)": {
                "speed": 35.0, "accuracy": 90.0, "duration": 10, "layout": "English",
                "rules": {"highlight": False, "backspace": "allowed", "scroll": "manual"},
                "desc": "NVS JSA English Typing test. Target: 35 WPM / 90% accuracy.",
                "text": "Navodaya Vidyalaya Samiti administers residential co-educational schools across India. Junior Secretariat Assistants perform essential administrative and ledger-keeping services in regional offices and school campuses. Candidates must qualify the English typing test with speed."
            },
            "JKSSB Junior Assistant (English)": {
                "speed": 35.0, "accuracy": 90.0, "duration": 10, "layout": "English",
                "rules": {"highlight": False, "backspace": "allowed", "scroll": "manual"},
                "desc": "Jammu & Kashmir SSB Junior Assistant. Target: 35 WPM / 90% accuracy.",
                "text": "The Jammu and Kashmir Services Selection Board conducts state-level recruitments for ministerial departments. The typing test is a qualifying gateway where candidates must demonstrate a sustained typing speed of thirty-five words per minute on computers before appearing for the exams."
            },
            "Beltron DEO Typing Test (English)": {
                "speed": 30.0, "accuracy": 90.0, "duration": 10, "layout": "English",
                "rules": {"highlight": True, "backspace": "allowed", "scroll": "auto"},
                "desc": "Bihar Beltron DEO English. Target: 30 WPM. Highlight: Enabled.",
                "text": "Bihar State Electronics Development Corporation Limited (Beltron) provides contract manpower to various departments of the Bihar Government. Data Entry Operators are selected based on computer knowledge and typing tests, where candidates must achieve a minimum of thirty words per minute."
            },
            "Beltron DEO Typing Test (Hindi)": {
                "speed": 25.0, "accuracy": 90.0, "duration": 10, "layout": "Hindi (Remington GAIL)",
                "rules": {"highlight": True, "backspace": "allowed", "scroll": "auto"},
                "desc": "Bihar Beltron DEO Hindi. Target: 25 WPM. Highlight: Enabled.",
                "text": "बिहार बेल्ट्रॉन डेटा एंट्री ऑपरेटर भर्ती परीक्षा के लिए हिंदी टाइपिंग टेस्ट अनिवार्य कौशल परीक्षण है। इस परीक्षा में न्यूनतम पच्चीस शब्द प्रति मिनट की गति के साथ सफलता अर्जित की जा सकती है। कंप्यूटर स्क्रीन पर त्रुटियों और शब्दों को स्पष्ट रूप से दर्शाया जाता है जिससे सटीकता बनी रहती है।"
            },
            "DSSSB LDC / JJA Typing Test (English)": {
                "speed": 35.0, "accuracy": 90.0, "duration": 10, "layout": "English",
                "rules": {"highlight": False, "backspace": "allowed", "scroll": "manual"},
                "desc": "DSSSB LDC / JJA English Typing. Target: 35 WPM / 90% accuracy.",
                "text": "The Delhi Subordinate Services Selection Board recruits staff for Delhi Municipal Corporations and government departments. The Junior Judicial Assistant and LDC positions require robust clerical speeds, tested over a ten-minute session to ensure steady accuracy under exam conditions."
            },
            "Bihar Civil Court Typist (English)": {
                "speed": 40.0, "accuracy": 90.0, "duration": 10, "layout": "English",
                "rules": {"highlight": False, "backspace": "allowed", "scroll": "manual"},
                "desc": "Bihar Civil Court Typist English. Target: 40 WPM / 90% accuracy.",
                "text": "Deposition writers and typists in Bihar District Civil Courts are responsible for recording court testimonies and dictations. Candidates are evaluated on legal and general terminologies, needing a speed of forty words per minute to pass the computer-based typing skill examination."
            },
            "Bihar Civil Court Typist (Hindi)": {
                "speed": 30.0, "accuracy": 90.0, "duration": 10, "layout": "Hindi (Remington GAIL)",
                "rules": {"highlight": False, "backspace": "allowed", "scroll": "manual"},
                "desc": "Bihar Civil Court Typist Hindi. Target: 30 WPM. Layout: Remington.",
                "text": "बिहार सिविल कोर्ट में हिंदी आशुलिपिक और टाइपिस्ट के पदों के लिए चयन प्रक्रिया अत्यंत प्रतिस्पर्धी है। हिंदी टाइपिंग परीक्षा में सफल होने के लिए अभ्यर्थियों को न्यूनतम तीस शब्द प्रति मिनट की गति प्रदर्शित करनी होती है। दैनिक अदालती कार्यवाही और बयानों को दर्ज करने में यह कौशल अति आवश्यक है।"
            },
            "Supreme Court JCA Typing Test (English)": {
                "speed": 35.0, "accuracy": 97.0, "duration": 10, "layout": "English",
                "rules": {"highlight": False, "backspace": "allowed", "scroll": "manual"},
                "desc": "Supreme Court Junior Court Assistant JCA. Target: 35 WPM / 97% accuracy.",
                "text": "The Supreme Court of India is the highest judicial forum and final court of appeal under the Constitution. Junior Court Assistants handle crucial legal registries, case listings, and judicial briefs. The typing test requires thirty-five words per minute with exceptionally high precision."
            },
            "DDA ASO / JSA Typing Test (English)": {
                "speed": 35.0, "accuracy": 90.0, "duration": 10, "layout": "English",
                "rules": {"highlight": False, "backspace": "allowed", "scroll": "manual"},
                "desc": "DDA ASO / JSA English Typing. Target: 35 WPM / 90% accuracy.",
                "text": "The Delhi Development Authority is responsible for planning and developing infrastructure in the national capital. Junior Secretariat Assistants carry out file work, public grievance entries, and clerical support. The qualifying typing speed is thirty-five words per minute."
            },
            "EMRS JSA Typing Test (English)": {
                "speed": 35.0, "accuracy": 90.0, "duration": 10, "layout": "English",
                "rules": {"highlight": False, "backspace": "allowed", "scroll": "manual"},
                "desc": "EMRS JSA English Typing. Target: 35 WPM / 90% accuracy.",
                "text": "Eklavya Model Residential Schools provide quality middle and high school education to Scheduled Tribe students in remote areas. Junior Secretariat Assistants manage institutional databases and local campus offices, requiring a speed of thirty-five words per minute to qualify."
            },
            "BSF HCM Typing Test (English)": {
                "speed": 35.0, "accuracy": 95.0, "duration": 10, "layout": "English",
                "rules": {"highlight": False, "backspace": "allowed", "scroll": "manual"},
                "desc": "BSF Head Constable Ministerial. Target: 35 WPM, Max 5% errors.",
                "text": "The Border Security Force is India's primary border defense organization. Ministerial staff in the BSF coordinate logistical documents, intelligence briefs, and internal office management. The typing skill test is highly competitive with a maximum permissible error limit of five percent."
            },
            "UKPSC RO / ARO Typing Test (Hindi)": {
                "speed": 25.0, "accuracy": 90.0, "duration": 10, "layout": "Hindi (Krutidev)",
                "rules": {"highlight": False, "backspace": "allowed", "scroll": "manual"},
                "desc": "Uttarakhand Public Service Commission RO/ARO Hindi. Target: 25 WPM.",
                "text": "उत्तराखंड लोक सेवा आयोग द्वारा समीक्षा अधिकारी और सहायक समीक्षा अधिकारी पदों के लिए मुख्य परीक्षा के पश्चात कंप्यूटर टाइपिंग टेस्ट आयोजित किया जाता है। हिंदी टाइपिंग के लिए न्यूनतम पच्चीस शब्द प्रति मिनट की गति के साथ शुद्धता और कंप्यूटर का आधारभूत ज्ञान आवश्यक है।"
            },
            "MPSC Clerk Typist (English)": {
                "speed": 40.0, "accuracy": 90.0, "duration": 10, "layout": "English",
                "rules": {"highlight": False, "backspace": "allowed", "scroll": "manual"},
                "desc": "Maharashtra PSC Clerk Typist English. Target: 40 WPM.",
                "text": "The Maharashtra Public Service Commission recruits candidates for civil administration in the state of Maharashtra. Clerk Typists in government offices must possess high-speed typing capabilities, requiring a minimum speed of forty words per minute on standard computer terminals."
            },
            "MPSC Clerk Typist (Hindi)": {
                "speed": 30.0, "accuracy": 90.0, "duration": 10, "layout": "Hindi (Remington GAIL)",
                "rules": {"highlight": False, "backspace": "allowed", "scroll": "manual"},
                "desc": "Maharashtra PSC Clerk Typist Hindi. Target: 30 WPM.",
                "text": "महाराष्ट्र लोक सेवा आयोग द्वारा आयोजित लिपिक टाइपिस्ट परीक्षा में हिंदी विकल्प चुनने वाले अभ्यर्थियों का टाइपिंग कौशल परीक्षण किया जाता है। इस परीक्षा में न्यूनतम तीस शब्द प्रति मिनट की गति प्राप्त करना अनिवार्य है। लगातार और सही अभ्यास ही इस परीक्षा में सफलता दिला सकता है।"
            },
            "AIIMS CRE Typing Test (English)": {
                "speed": 35.0, "accuracy": 90.0, "duration": 10, "layout": "English",
                "rules": {"highlight": False, "backspace": "allowed", "scroll": "manual"},
                "desc": "AIIMS CRE Typing Test. Target: 35 WPM / 90% accuracy.",
                "text": "The All India Institute of Medical Sciences conducts Common Recruitment Examinations for administrative and clerk positions. Administrative Assistants must quickly enter medical and logistics data. The computer test requires a sustained speed of thirty-five words per minute."
            },
            "UPSSSC Junior Assistant (English)": {
                "speed": 30.0, "accuracy": 90.0, "duration": 5, "layout": "English",
                "rules": {"highlight": False, "backspace": "allowed", "scroll": "manual"},
                "desc": "UPSSSC Junior Assistant English. Target: 30 WPM / 90% accuracy.",
                "text": "The Uttar Pradesh Subordinate Services Selection Commission conducts examinations for Junior Assistant vacancies in departments. The typing test consists of five minutes of English typing where candidates must reach thirty words per minute with excellent precision."
            },
            "UPSSSC Junior Assistant (Hindi)": {
                "speed": 25.0, "accuracy": 90.0, "duration": 5, "layout": "Hindi (Remington GAIL)",
                "rules": {"highlight": False, "backspace": "allowed", "scroll": "manual"},
                "desc": "UPSSSC Junior Assistant Hindi. Target: 25 WPM / 90% accuracy.",
                "text": "उत्तर प्रदेश अधीनस्थ सेवा चयन आयोग द्वारा कनिष्ठ सहायक पदों के लिए आयोजित पांच मिनट की हिंदी टाइपिंग परीक्षा में न्यूनतम पच्चीस शब्द प्रति मिनट की गति होना आवश्यक है। अभ्यर्थियों को परीक्षा में एकाग्रता बनाए रखते हुए तीव्र गति से शब्द टाइप करने का अभ्यास करना चाहिए।"
            }
        }
        # Load default view
        self.load_view(self.current_view)

    def toggle_fullscreen(self, event=None):
        state = not self.attributes("-fullscreen")
        self.attributes("-fullscreen", state)
        return "break"

    def exit_fullscreen(self, event=None):
        self.attributes("-fullscreen", False)
        return "break"

    def on_view_change(self, view_id):
        # Restore Sidebar and normal padding in case they were hidden by exam mode
        if view_id != "dashboard" and view_id != "welcome":
            self.sidebar.grid(row=0, column=0, sticky="nsew")
            self.grid_columnconfigure(0, weight=0)
            self.grid_columnconfigure(1, weight=1)
            self.content_frame.config(padx=20, pady=20)
        
        # Stop any active typing timers if switching pages
        if self.active_test_arena:
            self.active_test_arena.timer_started = False
            self.active_test_arena = None
            
        self.current_view = view_id
        self.load_view(view_id)

    def select_language_and_goto(self, mode):
        if mode == "english":
            self.sidebar.set_mode("english")
            self.on_view_change("english_typing")
        elif mode == "hindi":
            self.sidebar.set_mode("hindi")
            self.on_view_change("hindi_typing")
        elif mode == "exam":
            self.sidebar.set_mode("exam")
            self.on_view_change("mock_exams")

    def clear_content_frame(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()

    def load_view(self, view_id):
        self.clear_content_frame()
        
        # Hide sidebar on dashboard (home screen) or welcome onboarding screen
        if view_id == "dashboard" or view_id == "welcome":
            self.sidebar.grid_forget()
            self.grid_columnconfigure(0, weight=0)
            self.grid_columnconfigure(1, weight=1)
            # Re-grid content_frame to column 0 to take full width when sidebar is hidden
            self.content_frame.grid(row=0, column=0, columnspan=2, sticky="nsew")
            self.content_frame.config(padx=0, pady=0)
            if view_id == "dashboard":
                self.render_dashboard()
            else:
                self.render_welcome_screen()
        else:
            self.sidebar.grid(row=0, column=0, sticky="nsew")
            self.content_frame.grid(row=0, column=1, columnspan=1, sticky="nsew")
            self.grid_columnconfigure(0, weight=0)
            self.grid_columnconfigure(1, weight=1)
            self.content_frame.config(padx=20, pady=20)
            
            # Sub-router
            if view_id == "english_typing":
                self.render_lessons_selection("English")
            elif view_id == "hindi_typing":
                self.render_lessons_selection("Hindi")
            elif view_id == "numeric_typing":
                self.render_numeric_selection()
            elif view_id == "mock_exams":
                self.render_mock_exams()
            elif view_id == "custom_test":
                self.render_custom_test()
            elif view_id == "history":
                self.render_history()
            elif view_id == "settings":
                self.render_settings()
            elif view_id == "user_management":
                self.render_user_management()
            elif view_id == "help":
                self.render_help()

    # ==================== VIEW RENDERING METHODS ====================

    def render_dashboard(self):
        # Outer grid wrapper spanning the full content_frame
        dashboard_frame = tk.Frame(self.content_frame)
        dashboard_frame.pack(fill="both", expand=True)
        dashboard_frame.grid_columnconfigure(0, weight=1, uniform="equal")
        dashboard_frame.grid_columnconfigure(1, weight=1, uniform="equal")
        dashboard_frame.grid_rowconfigure(0, weight=1)
        
        # 1. Left Half: Green (#10b981)
        left_half = tk.Frame(dashboard_frame, bg="#10b981")
        left_half.grid(row=0, column=0, sticky="nsew")
        
        # Center contents inside left_half
        left_center = tk.Frame(left_half, bg="#10b981")
        left_center.place(relx=0.5, rely=0.5, anchor="center")
        
        # Learn Icon
        tk.Label(left_center, text="📖", font=("Segoe UI", 96), bg="#10b981", fg="white").pack(pady=10)
        
        tk.Label(left_center, text="LEARN & PRACTICE TUTOR", font=("Segoe UI", 20, "bold"), bg="#10b981", fg="white").pack(pady=5)
        tk.Label(left_center, text="Master touch typing layout keys, words, and paragraph lessons.", font=("Segoe UI", 10), bg="#10b981", fg="#e2e8f0").pack(pady=(0, 30))
        
        # Big Buttons
        btn_eng = tk.Button(
            left_center,
            text="Learn English 🔤",
            font=("Segoe UI", 14, "bold"),
            bg="white",
            fg="#10b981",
            activebackground="#e2e8f0",
            activeforeground="#10b981",
            bd=0,
            padx=40,
            pady=15,
            cursor="hand2",
            command=lambda: self.select_language_and_goto("english")
        )
        btn_eng.pack(fill="x", pady=10)
        
        btn_hin = tk.Button(
            left_center,
            text="Learn Hindi (हिंदी) 🕉️",
            font=("Segoe UI", 14, "bold"),
            bg="white",
            fg="#10b981",
            activebackground="#e2e8f0",
            activeforeground="#10b981",
            bd=0,
            padx=40,
            pady=15,
            cursor="hand2",
            command=lambda: self.select_language_and_goto("hindi")
        )
        btn_hin.pack(fill="x", pady=10)
        
        # 2. Right Half: Red (#ef4444)
        right_half = tk.Frame(dashboard_frame, bg="#ef4444")
        right_half.grid(row=0, column=1, sticky="nsew")
        
        # Center contents inside right_half
        right_center = tk.Frame(right_half, bg="#ef4444")
        right_center.place(relx=0.5, rely=0.5, anchor="center")
        
        # Exam / Trophy Icon
        tk.Label(right_center, text="🏆", font=("Segoe UI", 96), bg="#ef4444", fg="white").pack(pady=10)
        
        tk.Label(right_center, text="GOVERNMENT EXAM ARENA", font=("Segoe UI", 20, "bold"), bg="#ef4444", fg="white").pack(pady=5)
        tk.Label(right_center, text="Mimic official exam lab interfaces with strict countdown rules.", font=("Segoe UI", 10), bg="#ef4444", fg="#fee2e2").pack(pady=(0, 30))
        
        # Big Exam Button
        btn_exam = tk.Button(
            right_center,
            text="Government Exam / Test 🏁",
            font=("Segoe UI", 14, "bold"),
            bg="white",
            fg="#ef4444",
            activebackground="#fee2e2",
            activeforeground="#ef4444",
            bd=0,
            padx=40,
            pady=15,
            cursor="hand2",
            command=lambda: self.select_language_and_goto("exam")
        )
        btn_exam.pack(fill="x", pady=10)

    def get_selected_exam_name(self):
        try:
            selection = self.exam_listbox.curselection()
            if selection:
                idx = selection[0]
                return self.filtered_exams[idx]
        except Exception:
            pass
        return "SSC CGL DEST (English)"

    def filter_exam_list(self, *args):
        query = self.exam_search_var.get().strip().lower()
        self.exam_listbox.delete(0, "end")
        
        self.filtered_exams = []
        for name in sorted(self.exam_database.keys()):
            if not query or query in name.lower():
                self.filtered_exams.append(name)
                self.exam_listbox.insert("end", f"  {name}")
                
        if self.filtered_exams:
            self.exam_listbox.select_set(0)
            self.update_exam_details()

    def on_exam_selected_from_list(self, event=None):
        self.update_exam_details()

    def update_exam_details(self, *args):
        self.repack_exam_widgets()
        exam_name = self.get_selected_exam_name()
        exam_info = self.exam_database.get(exam_name, self.exam_database["SSC CGL DEST (English)"])
        
        rules = exam_info["rules"]
        highlight_str = "ENABLED" if rules["highlight"] else "DISABLED"
        backspace_str = "ALLOWED" if rules["backspace"] == "allowed" else "ALLOWED (with error penalty)" if rules["backspace"] == "count_only" else "BLOCKED (completely disabled)"
        scroll_str = "AUTO" if rules["scroll"] == "auto" else "MANUAL"
        
        rules_desc = (
            f"• Exam Name: {exam_name}\n"
            f"• Description: {exam_info['desc']}\n"
            f"• Duration: {exam_info['duration']} minutes\n"
            f"• Required Net Speed: {exam_info['speed']} WPM\n"
            f"• Required Accuracy: {exam_info['accuracy']}%\n"
            f"• Language/Layout: {exam_info['layout']}\n"
            f"• Word Highlighting: {highlight_str}\n"
            f"• Backspace Policy: {backspace_str}\n"
            f"• Scroll Mode: {scroll_str}"
        )
        self.exam_rules_label.config(text=rules_desc)

    def repack_exam_widgets(self):
        self.exam_layout_frame.pack_forget()
        self.exam_cand_frame.pack_forget()
        self.exam_pattern_frame.pack_forget()
        self.exam_launch_btn.pack_forget()
        
        exam_name = self.get_selected_exam_name()
        exam_info = self.exam_database.get(exam_name, self.exam_database["SSC CGL DEST (English)"])
        is_hindi_exam = exam_info["layout"] != "English"
        
        if is_hindi_exam:
            self.exam_layout_frame.pack(fill="x", pady=2)
            if "Krutidev" in exam_name:
                self.exam_hindi_layout_var.set("Hindi (Krutidev)")
            elif "Inscript" in exam_name:
                self.exam_hindi_layout_var.set("Hindi (Inscript)")
            else:
                self.exam_hindi_layout_var.set("Hindi (Remington GAIL)")
            
        self.exam_cand_frame.pack(fill="x", pady=8)
        self.exam_pattern_frame.pack(fill="both", expand=True, pady=5)
        self.exam_launch_btn.pack(fill="x", pady=(10, 0))

    def launch_mock_exam(self):
        exam_name = self.get_selected_exam_name()
        exam_info = self.exam_database.get(exam_name, self.exam_database["SSC CGL DEST (English)"])
        cand_name = self.exam_cand_name_entry.get().strip() or "Demo Candidate"
        cand_roll = self.exam_cand_roll_entry.get().strip() or "99214051"
        
        duration = exam_info["duration"]
        rules = exam_info["rules"]
        text = exam_info["text"]
        
        is_hindi = exam_info["layout"] != "English"
        layout = exam_info["layout"]
        if is_hindi:
            layout = self.exam_hindi_layout_var.get()
            
        self.start_typing_arena(
            title=exam_name,
            text=text,
            layout=layout,
            duration_mins=duration,
            is_exam=True,
            rules=rules,
            cand_name=cand_name,
            cand_roll=cand_roll
        )

    def render_lessons_selection(self, lang_type):
        # Header
        header = tk.Frame(self.content_frame, bg=BG_MAIN)
        header.pack(fill="x", pady=(0, 15))
        
        tk.Label(header, text=f"{lang_type} Typing Lessons", font=("Segoe UI", 18, "bold"), fg=ACCENT_BLUE, bg=BG_MAIN).pack(anchor="w")
        tk.Label(header, text="Choose a lesson type to begin your training.", font=("Segoe UI", 10), fg="#64748b", bg=BG_MAIN).pack(anchor="w", pady=2)
        
        # Subnav for layouts if Hindi
        self.active_layout = "English"
        if lang_type == "Hindi":
            self.active_layout = "Hindi (Remington GAIL)"
            layout_select_frame = tk.Frame(self.content_frame, bg=BG_MAIN)
            layout_select_frame.pack(fill="x", pady=(0, 15))
            
            tk.Label(layout_select_frame, text="Active Layout Font Mapping:", font=("Segoe UI", 10, "bold"), fg=FG_MAIN, bg=BG_MAIN).pack(side="left", padx=5)
            
            self.layout_var = tk.StringVar(value="Remington GAIL")
            for text, val in [("Remington GAIL", "Hindi (Remington GAIL)"), ("Inscript", "Hindi (Inscript)"), ("Krutidev", "Hindi (Krutidev)")]:
                r = tk.Radiobutton(
                    layout_select_frame, 
                    text=text, 
                    value=val, 
                    variable=self.layout_var, 
                    bg=BG_MAIN, 
                    fg=FG_MAIN, 
                    font=("Segoe UI", 10),
                    command=self.update_active_layout
                )
                r.pack(side="left", padx=10)
                
        # Main Categories tabs: Key Practice, Word Practice, Paragraph Practice
        self.tabs_control = ttk.Notebook(self.content_frame)
        self.tabs_control.pack(fill="both", expand=True)
        
        lesson_data = ENGLISH_LESSONS if lang_type == "English" else HINDI_LESSONS
        
        self.create_lesson_tab("Key Practice Drills (Level 1)", lesson_data["key_practice"], self.active_layout)
        self.create_lesson_tab("Word Practice Drills (Level 2)", lesson_data["word_practice"], self.active_layout)
        self.create_lesson_tab("Paragraph Typing Lessons (Level 3)", lesson_data["paragraph_practice"], self.active_layout)

    def update_active_layout(self):
        self.active_layout = self.layout_var.get()

    def create_lesson_tab(self, tab_title, lessons_list, layout_name):
        frame = tk.Frame(self.tabs_control, bg=BG_CARD, padx=15, pady=15)
        self.tabs_control.add(frame, text=tab_title)
        
        # Listbox containing lessons
        list_frame = tk.Frame(frame, bg=BG_CARD)
        list_frame.pack(fill="both", expand=True)
        
        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side="right", fill="y")
        
        # Style listbox
        listbox = tk.Listbox(list_frame, font=("Segoe UI", 11), bg=BG_MAIN, fg=FG_MAIN, selectbackground=ACCENT_BLUE, selectforeground="white" if ACCENT_BLUE != "#38bdf8" else "#0f172a", bd=1, yscrollcommand=scrollbar.set)
        listbox.pack(fill="both", expand=True, side="left")
        scrollbar.config(command=listbox.yview)
        
        # Populate
        for lesson in lessons_list:
            listbox.insert("end", f"  •  {lesson['title']}")
            
        # Select first by default
        if lessons_list:
            listbox.selection_set(0)
            
        # Preview Pane
        preview_frame = tk.LabelFrame(frame, text="Exercise Content Preview", bg=BG_CARD, fg=ACCENT_BLUE, font=("Segoe UI", 10, "bold"), padx=10, pady=10)
        preview_frame.pack(fill="x", pady=(15, 10))
        
        preview_txt = tk.Text(preview_frame, height=3, wrap="word", font=("Segoe UI", 10), bg=BG_MAIN, fg=FG_MAIN, bd=0)
        preview_txt.pack(fill="x")
        preview_txt.insert("1.0", lessons_list[0]["text"] if lessons_list else "")
        preview_txt.config(state="disabled")
        
        # Bind double click or selection change
        def on_select(evt):
            w = evt.widget
            if w.curselection():
                idx = w.curselection()[0]
                preview_txt.config(state="normal")
                preview_txt.delete("1.0", "end")
                preview_txt.insert("1.0", lessons_list[idx]["text"])
                preview_txt.config(state="disabled")
        listbox.bind("<<ListboxSelect>>", on_select)
        
        # Duration selector
        dur_panel = tk.Frame(frame, bg=BG_CARD)
        dur_panel.pack(fill="x", pady=10)
        
        tk.Label(dur_panel, text="Set Practice Duration:", font=("Segoe UI", 10), bg=BG_CARD, fg=FG_MAIN).pack(side="left", padx=5)
        dur_var = tk.IntVar(value=5)
        dur_box = ttk.Combobox(dur_panel, textvariable=dur_var, values=[1, 2, 5, 10, 15, 20], width=8, state="readonly")
        dur_box.pack(side="left", padx=5)
        tk.Label(dur_panel, text="minutes", font=("Segoe UI", 10), bg=BG_CARD, fg=FG_MAIN).pack(side="left")
        
        # Launch Button
        btn_start = tk.Button(
            frame, 
            text="Start Typing Lesson 🚀", 
            font=("Segoe UI", 11, "bold"), 
            bg="#0f3d59", 
            fg="white", 
            bd=0, 
            padx=20, 
            pady=8,
            cursor="hand2",
            command=lambda: self.launch_selected_lesson(listbox, lessons_list, dur_var.get(), layout_name)
        )
        btn_start.pack(side="right", pady=5)

    def launch_selected_lesson(self, listbox, lessons_list, duration, fallback_layout):
        selection = listbox.curselection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a lesson from the list.")
            return
        idx = selection[0]
        lesson = lessons_list[idx]
        
        # Ensure we use self.active_layout if this is a Hindi list (updates dynamically via buttons)
        layout = fallback_layout
        if fallback_layout != "English":
            layout = self.active_layout
            
        self.start_typing_arena(lesson["title"], lesson["text"], layout, duration)

    def render_numeric_selection(self):
        # Header
        header = tk.Frame(self.content_frame, bg=BG_MAIN)
        header.pack(fill="x", pady=(0, 15))
        
        tk.Label(header, text="Numeric Keyboard Practice", font=("Segoe UI", 18, "bold"), fg=ACCENT_BLUE, bg=BG_MAIN).pack(anchor="w")
        tk.Label(header, text="Improve number row accuracy and speeds by typing strings of figures.", font=("Segoe UI", 10), fg="#64748b", bg=BG_MAIN).pack(anchor="w", pady=2)
        
        # Container frame
        frame = tk.Frame(self.content_frame, bg=BG_CARD, padx=20, pady=20, bd=1, relief="solid")
        frame.pack(fill="both", expand=True)
        
        scrollbar = tk.Scrollbar(frame)
        scrollbar.pack(side="right", fill="y")
        
        listbox = tk.Listbox(frame, font=("Segoe UI", 11), bg="#f8fafc", fg=FG_MAIN, selectbackground=ACCENT_BLUE, selectforeground="white", yscrollcommand=scrollbar.set)
        listbox.pack(fill="both", expand=True, side="left", padx=5)
        scrollbar.config(command=listbox.yview)
        
        for lesson in NUMERIC_LESSONS:
            listbox.insert("end", f"  •  {lesson['title']}")
            
        if NUMERIC_LESSONS:
            listbox.selection_set(0)
            
        dur_panel = tk.Frame(frame, bg=BG_CARD)
        dur_panel.pack(fill="x", side="bottom", pady=(15, 0))
        
        tk.Label(dur_panel, text="Set Duration:", font=("Segoe UI", 10), bg=BG_CARD, fg=FG_MAIN).pack(side="left", padx=5)
        dur_var = tk.IntVar(value=2)
        dur_box = ttk.Combobox(dur_panel, textvariable=dur_var, values=[1, 2, 5, 10], width=8, state="readonly")
        dur_box.pack(side="left", padx=5)
        
        btn_start = tk.Button(
            dur_panel, 
            text="Start Drill", 
            font=("Segoe UI", 10, "bold"), 
            bg="#0f3d59", 
            fg="white", 
            bd=0, 
            padx=15, 
            pady=6,
            cursor="hand2",
            command=lambda: self.launch_selected_numeric(listbox, dur_var.get())
        )
        btn_start.pack(side="right")

    def launch_selected_numeric(self, listbox, duration):
        selection = listbox.curselection()
        if not selection:
            return
        idx = selection[0]
        lesson = NUMERIC_LESSONS[idx]
        self.start_typing_arena(lesson["title"], lesson["text"], "English", duration)

    def render_mock_exams(self):
        header = tk.Frame(self.content_frame, bg=BG_MAIN)
        header.pack(fill="x", pady=(0, 15))
        
        tk.Label(header, text="Government Exam Arena 🏆", font=("Segoe UI", 18, "bold"), fg=ACCENT_BLUE, bg=BG_MAIN).pack(anchor="w")
        tk.Label(header, text="Select an official exam mockup, fill in candidate details, and launch.", font=("Segoe UI", 10), fg="#64748b", bg=BG_MAIN).pack(anchor="w", pady=2)
        
        # Outer card frame to house selectors
        exam_card = tk.Frame(self.content_frame, bg=BG_CARD, bd=1, relief="solid", padx=30, pady=25)
        exam_card.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Search & Select Exam
        search_frame = tk.Frame(exam_card, bg=BG_CARD)
        search_frame.pack(fill="x", pady=(5, 10))
        
        tk.Label(search_frame, text="Search/Filter Exams (e.g. SSC, Court, Police, JSA):", font=("Segoe UI", 10, "bold"), fg=FG_MAIN, bg=BG_CARD).pack(anchor="w", pady=(0, 2))
        
        self.exam_search_var = tk.StringVar()
        self.exam_search_entry = tk.Entry(search_frame, textvariable=self.exam_search_var, font=("Segoe UI", 11), bd=1, relief="solid", bg=BG_MAIN, fg=FG_MAIN, insertbackground=FG_MAIN)
        self.exam_search_entry.pack(fill="x", pady=(0, 5))
        self.exam_search_var.trace_add("write", self.filter_exam_list)
        
        # Scrollable Listbox for matching exams
        list_frame = tk.Frame(search_frame, bg=BG_CARD)
        list_frame.pack(fill="x", pady=2)
        
        scroll_list = ttk.Scrollbar(list_frame)
        scroll_list.pack(side="right", fill="y")
        
        self.exam_listbox = tk.Listbox(
            list_frame, 
            font=("Segoe UI", 10), 
            bg=BG_MAIN,
            fg=FG_MAIN,
            height=5, 
            bd=1, 
            relief="solid", 
            yscrollcommand=scroll_list.set, 
            selectbackground=ACCENT_BLUE,
            selectforeground="white" if ACCENT_BLUE != "#38bdf8" else "#0f172a",
            selectmode="single"
        )
        self.exam_listbox.pack(fill="x", side="left", expand=True)
        scroll_list.config(command=self.exam_listbox.yview)
        
        self.exam_listbox.bind("<<ListboxSelect>>", self.on_exam_selected_from_list)
        
        # Choose Hindi Exam Layout
        self.exam_layout_frame = tk.Frame(exam_card, bg=BG_CARD)
        tk.Label(self.exam_layout_frame, text="Select Hindi Keyboard Layout mapping:", font=("Segoe UI", 10, "bold"), fg=FG_MAIN, bg=BG_CARD).pack(anchor="w", pady=(5, 2))
        self.exam_hindi_layout_var = tk.StringVar(value="Hindi (Remington GAIL)")
        exam_layout_menu = ttk.Combobox(self.exam_layout_frame, textvariable=self.exam_hindi_layout_var, values=["Hindi (Remington GAIL)", "Hindi (Inscript)", "Hindi (Krutidev)"], font=("Segoe UI", 10), state="readonly")
        exam_layout_menu.pack(fill="x", pady=2)
        
        # Candidate Details Panel
        self.exam_cand_frame = tk.Frame(exam_card, bg=BG_CARD)
        self.exam_cand_frame.pack(fill="x", pady=10)
        
        tk.Label(self.exam_cand_frame, text="Candidate Name:", font=("Segoe UI", 10, "bold"), fg=FG_MAIN, bg=BG_CARD).grid(row=0, column=0, sticky="w", pady=5)
        self.exam_cand_name_entry = tk.Entry(self.exam_cand_frame, font=("Segoe UI", 11), bd=1, relief="solid", bg=BG_MAIN, fg=FG_MAIN, insertbackground=FG_MAIN)
        self.exam_cand_name_entry.insert(0, "Demo Candidate")
        self.exam_cand_name_entry.grid(row=0, column=1, sticky="ew", padx=(15, 0), pady=5)
        
        tk.Label(self.exam_cand_frame, text="Roll Number:", font=("Segoe UI", 10, "bold"), fg=FG_MAIN, bg=BG_CARD).grid(row=1, column=0, sticky="w", pady=5)
        self.exam_cand_roll_entry = tk.Entry(self.exam_cand_frame, font=("Segoe UI", 11), bd=1, relief="solid", bg=BG_MAIN, fg=FG_MAIN, insertbackground=FG_MAIN)
        self.exam_cand_roll_entry.insert(0, "99214051")
        self.exam_cand_roll_entry.grid(row=1, column=1, sticky="ew", padx=(15, 0), pady=5)
        
        self.exam_cand_frame.grid_columnconfigure(1, weight=1)
        
        # Pattern Details Info Pane
        self.exam_pattern_frame = tk.LabelFrame(exam_card, text="Simulated Exam Specifications", bg=BG_CARD, fg=ACCENT_BLUE, font=("Segoe UI", 10, "bold"), padx=15, pady=12)
        self.exam_pattern_frame.pack(fill="both", expand=True, pady=10)
        
        self.exam_rules_label = tk.Label(self.exam_pattern_frame, text="", font=("Segoe UI", 10), fg="#475569", bg=BG_CARD, justify="left", anchor="nw")
        self.exam_rules_label.pack(fill="both", expand=True)
        
        # Login and Start button
        self.exam_launch_btn = tk.Button(
            exam_card,
            text="Login & Launch Exam Console 🏁",
            font=("Segoe UI", 13, "bold"),
            bg="#059669",
            fg="white",
            bd=0,
            pady=12,
            cursor="hand2",
            command=self.launch_mock_exam
        )
        self.exam_launch_btn.pack(fill="x", pady=(15, 0))
        
        self.filter_exam_list()

    def render_custom_test(self):
        header = tk.Frame(self.content_frame, bg=BG_MAIN)
        header.pack(fill="x", pady=(0, 15))
        
        tk.Label(header, text="Custom Typing Test Settings", font=("Segoe UI", 18, "bold"), fg=ACCENT_BLUE, bg=BG_MAIN).pack(anchor="w")
        tk.Label(header, text="Paste your own test passage, select options, and test your speed.", font=("Segoe UI", 10), fg="#64748b", bg=BG_MAIN).pack(anchor="w", pady=2)
        
        frame = tk.Frame(self.content_frame, bg=BG_CARD, padx=20, pady=20, bd=1, relief="solid")
        frame.pack(fill="both", expand=True)
        
        # Grid input parameters
        left_p = tk.Frame(frame, bg=BG_CARD)
        left_p.pack(side="left", fill="both", expand=True, padx=(0, 15))
        
        tk.Label(left_p, text="Paste text below:", font=("Segoe UI", 10, "bold"), fg=FG_MAIN, bg=BG_CARD).pack(anchor="w")
        
        custom_txt = tk.Text(left_p, wrap="word", height=10, font=("Segoe UI", 11), bg="#f8fafc", fg=FG_MAIN, bd=1, relief="solid")
        custom_txt.pack(fill="both", expand=True, pady=5)
        default_text = "Paste your custom matter here to begin testing. Adjust layout, duration, and backspace configurations."
        custom_txt.insert("1.0", default_text)
        
        # Right pane (configurations)
        right_p = tk.Frame(frame, bg=BG_CARD, width=300)
        right_p.pack(side="right", fill="y", padx=(15, 0))
        
        # Language Layout selection
        tk.Label(right_p, text="Select Font Mapping Layout:", font=("Segoe UI", 10, "bold"), fg=FG_MAIN, bg=BG_CARD).pack(anchor="w", pady=5)
        c_layout = tk.StringVar(value="English")
        c_layout_menu = ttk.Combobox(right_p, textvariable=c_layout, values=["English", "Hindi (Remington GAIL)", "Hindi (Inscript)", "Hindi (Krutidev)"], state="readonly")
        c_layout_menu.pack(fill="x", pady=5)
        
        # Duration selection
        tk.Label(right_p, text="Select Duration:", font=("Segoe UI", 10, "bold"), fg=FG_MAIN, bg=BG_CARD).pack(anchor="w", pady=10)
        c_dur = tk.IntVar(value=10)
        c_dur_menu = ttk.Combobox(right_p, textvariable=c_dur, values=[1, 2, 5, 10, 15, 20], state="readonly")
        c_dur_menu.pack(fill="x", pady=5)
        
        # Backspace rule selection
        tk.Label(right_p, text="Backspace Policy:", font=("Segoe UI", 10, "bold"), fg=FG_MAIN, bg=BG_CARD).pack(anchor="w", pady=10)
        c_bs = tk.StringVar(value="allowed")
        c_bs_menu = ttk.Combobox(right_p, textvariable=c_bs, values=["allowed", "blocked", "count_only"], state="readonly")
        c_bs_menu.pack(fill="x", pady=5)
        
        # Highlights/scroll toggles
        c_hl = tk.BooleanVar(value=True)
        tk.Checkbutton(right_p, text="Highlight words", variable=c_hl, bg=BG_CARD, fg=FG_MAIN).pack(anchor="w", pady=5)
        
        c_sc = tk.BooleanVar(value=True)
        tk.Checkbutton(right_p, text="Auto-Scroll text", variable=c_sc, bg=BG_CARD, fg=FG_MAIN).pack(anchor="w", pady=5)
        
        # Launch Button
        def run_custom():
            text = custom_txt.get("1.0", "end - 1 chars").strip()
            if not text or text == default_text.strip():
                messagebox.showwarning("Warning", "Please enter a valid typing passage.")
                return
            rules = {
                "highlight": c_hl.get(),
                "backspace": c_bs.get(),
                "scroll": "auto" if c_sc.get() else "manual"
            }
            self.start_typing_arena("Custom Text Test", text, c_layout.get(), c_dur.get(), is_exam=True, rules=rules)
            
        tk.Button(
            right_p, 
            text="Launch Custom Test ⚡", 
            font=("Segoe UI", 11, "bold"), 
            bg="#0f3d59", 
            fg="white", 
            bd=0, 
            pady=10, 
            cursor="hand2",
            command=run_custom
        ).pack(fill="x", side="bottom", pady=20)

    def render_history(self):
        header = tk.Frame(self.content_frame, bg=BG_MAIN)
        header.pack(fill="x", pady=(0, 15))
        
        tk.Label(header, text="Typing Performance Logs", font=("Segoe UI", 18, "bold"), fg=ACCENT_BLUE, bg=BG_MAIN).pack(anchor="w")
        tk.Label(header, text="Review your full practice session log files and speeds over time.", font=("Segoe UI", 10), fg="#64748b", bg=BG_MAIN).pack(anchor="w", pady=2)
        
        frame = tk.Frame(self.content_frame, bg=BG_CARD, padx=15, pady=15, bd=1, relief="solid")
        frame.pack(fill="both", expand=True)
        
        # Table Scrollable Treeview
        tree_frame = tk.Frame(frame)
        tree_frame.pack(fill="both", expand=True)
        
        scroll = ttk.Scrollbar(tree_frame)
        scroll.pack(side="right", fill="y")
        
        cols = ("Date", "Test Name", "Layout", "Duration", "Elapsed", "Gross Speed", "Net Speed", "Accuracy", "Backspaces", "Errors")
        tree = ttk.Treeview(tree_frame, columns=cols, show="headings", yscrollcommand=scroll.set, height=15)
        tree.pack(fill="both", expand=True, side="left")
        scroll.config(command=tree.yview)
        
        # Configure columns widths and headers
        for col in cols:
            tree.heading(col, text=col)
            tree.column(col, width=95, anchor="center")
        tree.column("Test Name", width=140)
        
        # Load history
        hist = get_history(self.current_user, limit=100)
        for row in hist:
            # row: id, date, test_name, language, layout, duration, elapsed, gross_wpm, net_wpm, accuracy, backspaces, errors, strokes
            # convert duration/elapsed to mm:ss
            d_min, d_sec = divmod(row[5], 60)
            e_min, e_sec = divmod(row[6], 60)
            
            tree.insert("", "end", values=(
                row[1], # date
                row[2], # test_name
                row[4], # layout
                f"{d_min:02d}:{d_sec:02d}",
                f"{e_min:02d}:{e_sec:02d}",
                f"{row[7]:.1f} WPM",
                f"{row[8]:.1f} WPM",
                f"{row[9]:.1f}%",
                row[10],
                row[11]
            ))

    def render_settings(self):
        header = tk.Frame(self.content_frame, bg=BG_MAIN)
        header.pack(fill="x", pady=(0, 15))
        
        tk.Label(header, text="Application Settings & Customizations", font=("Segoe UI", 18, "bold"), fg=ACCENT_BLUE, bg=BG_MAIN).pack(anchor="w")
        
        frame = tk.Frame(self.content_frame, bg=BG_CARD, padx=25, pady=25, bd=1, relief="solid")
        frame.pack(fill="both", expand=True)
        
        # 1. Dark Theme toggle
        tk.Label(frame, text="Select Theme Mode:", font=("Segoe UI", 11, "bold"), fg=FG_MAIN, bg=BG_CARD).pack(anchor="w", pady=5)
        theme_var = tk.StringVar(value=settings_manager.get("theme"))
        theme_menu = ttk.Combobox(frame, textvariable=theme_var, values=["light", "dark"], state="readonly", width=30)
        theme_menu.pack(anchor="w", pady=5)
        
        # 2. Error Sound Beep toggle
        tk.Label(frame, text="Beep Sound on Typing Errors:", font=("Segoe UI", 11, "bold"), fg=FG_MAIN, bg=BG_CARD).pack(anchor="w", pady=10)
        sound_var = tk.BooleanVar(value=settings_manager.get("error_sound_enabled"))
        tk.Checkbutton(frame, text="Enable Windows Message Beep alerts on typos", variable=sound_var, font=("Segoe UI", 10), bg=BG_CARD, fg=FG_MAIN).pack(anchor="w", pady=5)
        
        # 3. Default Font Size
        tk.Label(frame, text="Default Text Size (px):", font=("Segoe UI", 11, "bold"), fg=FG_MAIN, bg=BG_CARD).pack(anchor="w", pady=10)
        font_var = tk.IntVar(value=settings_manager.get("font_size"))
        font_menu = ttk.Combobox(frame, textvariable=font_var, values=[12, 14, 16, 18, 20, 22, 24, 26, 28], state="readonly", width=30)
        font_menu.pack(anchor="w", pady=5)
        
        # Save action
        def save_settings():
            settings_manager.set("theme", theme_var.get())
            settings_manager.set("error_sound_enabled", sound_var.get())
            settings_manager.set("font_size", font_var.get())
            
            # Re-apply theme globally
            update_theme_globals()
            self.configure(bg=BG_MAIN)
            self.content_frame.config(bg=BG_MAIN)
            
            # Re-apply theme to sidebar
            self.sidebar.update_theme_colors()
            
            # Reload settings view to reflect changes
            self.load_view("settings")
            messagebox.showinfo("Success", "Settings saved successfully.")
            
        tk.Button(frame, text="Save Configurations", font=("Segoe UI", 11, "bold"), bg=ACCENT_BLUE, fg="white" if ACCENT_BLUE != "#38bdf8" else "#0f172a", bd=0, padx=20, pady=8, cursor="hand2", command=save_settings).pack(side="bottom", anchor="e", pady=20)

    def render_user_management(self):
        header = tk.Frame(self.content_frame, bg=BG_MAIN)
        header.pack(fill="x", pady=(0, 15))
        
        tk.Label(header, text="User Profiles Settings", font=("Segoe UI", 18, "bold"), fg=ACCENT_BLUE, bg=BG_MAIN).pack(anchor="w")
        tk.Label(header, text="Manage local student accounts for labs, or switch between existing profiles.", font=("Segoe UI", 10), fg="#64748b", bg=BG_MAIN).pack(anchor="w", pady=2)
        
        main_frame = tk.Frame(self.content_frame, bg=BG_MAIN)
        main_frame.pack(fill="both", expand=True)
        
        # Center card container for user profiles
        card = tk.Frame(main_frame, bg=BG_CARD, padx=40, pady=40, bd=1, relief="solid")
        card.place(relx=0.5, rely=0.5, anchor="center", width=550, height=480)
        
        tk.Label(card, text="🖥️ Local Student Profiles", font=("Segoe UI", 16, "bold"), fg=ACCENT_BLUE, bg=BG_CARD).pack(pady=(0, 15))
        
        # Active User Info
        info_frame = tk.Frame(card, bg=BG_CARD, pady=10)
        info_frame.pack(fill="x")
        tk.Label(info_frame, text="Active Profile:", font=("Segoe UI", 11, "bold"), fg=FG_MAIN, bg=BG_CARD).pack(side="left")
        self.active_user_lbl = tk.Label(info_frame, text=self.current_user, font=("Segoe UI", 11, "bold"), fg="#10b981", bg=BG_CARD)
        self.active_user_lbl.pack(side="left", padx=5)
        
        # Switch User Dropdown
        tk.Label(card, text="Switch to Existing Profile:", font=("Segoe UI", 10, "bold"), fg=FG_MAIN, bg=BG_CARD).pack(anchor="w", pady=(15, 5))
        
        users_list = get_all_users()
        user_names = [u[0] for u in users_list]
        
        user_select_var = tk.StringVar()
        if self.current_user in user_names:
            user_select_var.set(self.current_user)
        elif user_names:
            user_select_var.set(user_names[0])
            
        user_dropdown = ttk.Combobox(card, textvariable=user_select_var, values=user_names, state="readonly", font=("Segoe UI", 10))
        user_dropdown.pack(fill="x", pady=5)
        
        def switch_user():
            selected = user_select_var.get()
            if selected:
                self.current_user = selected
                self.is_online = False
                self.sidebar.update_user_profile(self.current_user, self.is_online)
                self.active_user_lbl.config(text=self.current_user)
                self.render_user_management() # reload to update fields
                messagebox.showinfo("Profile Switched", f"Successfully switched to profile: {selected}")
                
        tk.Button(card, text="Switch Active Profile ➔", font=("Segoe UI", 11, "bold"), bg=ACCENT_BLUE, fg="white" if ACCENT_BLUE != "#38bdf8" else "#0f172a", bd=0, pady=8, cursor="hand2", command=switch_user).pack(fill="x", pady=10)
        
        # Create New Profile
        tk.Label(card, text="Create New Local Profile:", font=("Segoe UI", 10, "bold"), fg=FG_MAIN, bg=BG_CARD).pack(anchor="w", pady=(15, 5))
        
        new_name_var = tk.StringVar()
        new_name_entry = tk.Entry(card, textvariable=new_name_var, font=("Segoe UI", 11), bg=BG_MAIN, fg=FG_MAIN, bd=1, relief="solid")
        new_name_entry.pack(fill="x", pady=5, ipady=4)
        
        def make_new_user():
            name = new_name_var.get().strip()
            if not name:
                messagebox.showerror("Error", "Username cannot be empty.")
                return
            if len(name) > 20:
                messagebox.showerror("Error", "Username must be 20 characters or less.")
                return
            name = "".join([c for c in name if c.isalnum() or c in " _-"])[:20]
            if not name:
                messagebox.showerror("Error", "Username contains invalid characters.")
                return
            
            success = create_local_user(name)
            if success:
                self.current_user = name
                self.is_online = False
                self.sidebar.update_user_profile(self.current_user, self.is_online)
                self.render_user_management() # Reload
                messagebox.showinfo("Success", f"Local profile '{name}' created and selected successfully!")
            else:
                messagebox.showerror("Error", f"Profile '{name}' already exists.")
                
        tk.Button(card, text="Create Local Profile ➕", font=("Segoe UI", 11, "bold"), bg="#10b981", fg="white", bd=0, pady=8, cursor="hand2", command=make_new_user).pack(fill="x", pady=10)

    def render_welcome_screen(self):
        welcome_frame = tk.Frame(self.content_frame, bg=BG_MAIN)
        welcome_frame.pack(fill="both", expand=True)
        
        # Logo Icon and Application Title (Header)
        header_frame = tk.Frame(welcome_frame, bg=BG_MAIN)
        header_frame.pack(fill="x", pady=(35, 15))
        
        tk.Label(header_frame, text="⌨️", font=("Segoe UI", 44), bg=BG_MAIN, fg=ACCENT_BLUE).pack()
        tk.Label(header_frame, text="OpenSource Typing Tutor", font=("Segoe UI", 24, "bold"), fg=ACCENT_BLUE, bg=BG_MAIN).pack(pady=2)
        tk.Label(header_frame, text="Prepare for exams, practice layouts, and track progress locally.", font=("Segoe UI", 10), fg="#64748b", bg=BG_MAIN).pack()
        
        # Cards container for side-by-side choices
        cards_frame = tk.Frame(welcome_frame, bg=BG_MAIN)
        cards_frame.pack(pady=10)
        
        # 1. Left Card: Guest Mode
        left_card = tk.Frame(cards_frame, bg=BG_CARD, padx=30, pady=25, bd=1, relief="solid", width=380, height=380)
        left_card.pack_propagate(False)
        left_card.pack(side="left", padx=15)
        
        tk.Label(left_card, text="👤  Guest Mode", font=("Segoe UI", 14, "bold"), fg=ACCENT_BLUE, bg=BG_CARD).pack(pady=(10, 15))
        tk.Label(
            left_card,
            text="Start typing immediately.\nYour performance history will not be saved or tracked under a custom profile name.",
            font=("Segoe UI", 10),
            fg="#64748b",
            bg=BG_CARD,
            wraplength=310,
            justify="center"
        ).pack(pady=(0, 45))
        
        def continue_as_guest():
            self.current_user = "Guest"
            self.is_online = False
            self.sidebar.update_user_profile(self.current_user, self.is_online)
            self.load_view("dashboard")
            
        guest_btn = tk.Button(
            left_card,
            text="Continue as Guest ➔",
            font=("Segoe UI", 11, "bold"),
            bg=ACCENT_BLUE,
            fg="white" if ACCENT_BLUE != "#38bdf8" else "#0f172a",
            activebackground="#0e7490",
            activeforeground="white",
            bd=0,
            pady=12,
            cursor="hand2",
            command=continue_as_guest
        )
        guest_btn.pack(fill="x", side="bottom", pady=10)
        
        # 2. Right Card: Student Profiles Center
        right_card = tk.Frame(cards_frame, bg=BG_CARD, padx=30, pady=25, bd=1, relief="solid", width=380, height=380)
        right_card.pack_propagate(False)
        right_card.pack(side="left", padx=15)
        
        tk.Label(right_card, text="🖥️  Student Profiles Center", font=("Segoe UI", 14, "bold"), fg=ACCENT_BLUE, bg=BG_CARD).pack(pady=(10, 5))
        
        # Load existing users
        from database import get_all_users, create_local_user
        users = get_all_users()
        user_names = [u[0] for u in users]
        
        # Select Profile Section
        select_frame = tk.Frame(right_card, bg=BG_CARD)
        select_frame.pack(fill="x", pady=5)
        
        tk.Label(select_frame, text="Select Existing Profile:", font=("Segoe UI", 9, "bold"), fg=FG_MAIN, bg=BG_CARD).pack(anchor="w", pady=(5, 2))
        
        user_select_var = tk.StringVar()
        if user_names:
            user_select_var.set(user_names[0])
            
        user_dropdown = ttk.Combobox(select_frame, textvariable=user_select_var, values=user_names, state="readonly", font=("Segoe UI", 10))
        user_dropdown.pack(fill="x", pady=2)
        
        def select_profile():
            name = user_select_var.get()
            if not name:
                messagebox.showerror("Error", "Please select a profile.")
                return
            self.current_user = name
            self.is_online = False
            self.sidebar.update_user_profile(self.current_user, self.is_online)
            self.load_view("dashboard")
            messagebox.showinfo("Profile Loaded", f"Switched to profile '{name}'.")
            
        load_btn = tk.Button(
            select_frame,
            text="Login / Switch to Profile",
            font=("Segoe UI", 9, "bold"),
            bg="#334155" if BG_MAIN == "#f1f5f9" else "#475569",
            fg="white",
            bd=0,
            pady=5,
            cursor="hand2",
            command=select_profile
        )
        load_btn.pack(fill="x", pady=4)
        
        # Divider line
        divider = tk.Frame(right_card, height=1, bg="#cbd5e1")
        divider.pack(fill="x", pady=10)
        
        # Create Profile Section
        create_section = tk.Frame(right_card, bg=BG_CARD)
        create_section.pack(fill="x")
        
        tk.Label(create_section, text="Create New Local Account:", font=("Segoe UI", 9, "bold"), fg=FG_MAIN, bg=BG_CARD).pack(anchor="w", pady=(0, 2))
        
        name_var = tk.StringVar()
        entry = tk.Entry(create_section, textvariable=name_var, font=("Segoe UI", 10), bd=1, relief="solid")
        entry.pack(fill="x", pady=2, ipady=3)
        
        def create_new():
            name = name_var.get().strip()
            if not name:
                messagebox.showerror("Error", "Please enter a profile name.")
                return
            name = "".join([c for c in name if c.isalnum() or c in " _-"])[:20]
            if not name:
                messagebox.showerror("Error", "Profile name contains invalid characters.")
                return
            
            if create_local_user(name):
                self.current_user = name
                self.is_online = False
                self.sidebar.update_user_profile(self.current_user, self.is_online)
                self.load_view("dashboard")
                messagebox.showinfo("Success", f"Profile '{name}' created and loaded.")
            else:
                messagebox.showerror("Error", f"Profile '{name}' already exists.")
                
        create_btn = tk.Button(
            create_section,
            text="Create & Load Profile ➕",
            font=("Segoe UI", 9, "bold"),
            bg="#10b981",
            fg="white",
            bd=0,
            pady=6,
            cursor="hand2",
            command=create_new
        )
        create_btn.pack(fill="x", pady=5)

    def open_local_profile_manager(self):
        manager_win = tk.Toplevel(self)
        manager_win.title("Switch / Create Local Profile")
        manager_win.geometry("400x480")
        manager_win.resizable(False, False)
        manager_win.configure(bg=BG_CARD)
        
        x = self.winfo_x() + (self.winfo_width() // 2) - 200
        y = self.winfo_y() + (self.winfo_height() // 2) - 240
        manager_win.geometry(f"+{x}+{y}")
        
        manager_win.transient(self)
        manager_win.grab_set()
        
        tk.Label(manager_win, text="🖥️ Local Profile Manager", font=("Segoe UI", 16, "bold"), fg=ACCENT_BLUE, bg=BG_CARD).pack(pady=(20, 5))
        tk.Label(manager_win, text="Select an existing profile or create a new one.", font=("Segoe UI", 10), fg="#64748b", bg=BG_CARD).pack()
        
        # Create Frame
        create_frame = tk.LabelFrame(manager_win, text="Create New Local Account", font=("Segoe UI", 9, "bold"), bg=BG_CARD, fg=FG_MAIN, bd=1, padx=15, pady=10)
        create_frame.pack(fill="x", padx=20, pady=15)
        
        name_var = tk.StringVar()
        entry = tk.Entry(create_frame, textvariable=name_var, font=("Segoe UI", 11), bd=1, relief="solid")
        entry.pack(side="left", fill="x", expand=True, ipady=4, padx=(0, 10))
        
        def create_new():
            name = name_var.get().strip()
            if not name:
                messagebox.showerror("Error", "Please enter a profile name.")
                return
            name = "".join([c for c in name if c.isalnum() or c in " _-"])[:20]
            if not name:
                messagebox.showerror("Error", "Profile name contains invalid characters.")
                return
            
            # Check if user already exists
            from database import create_local_user
            if create_local_user(name):
                self.current_user = name
                self.is_online = False
                self.sidebar.update_user_profile(self.current_user, self.is_online)
                self.load_view("dashboard")
                manager_win.destroy()
                messagebox.showinfo("Success", f"Profile '{name}' created and loaded.")
            else:
                messagebox.showerror("Error", f"Profile '{name}' already exists.")

        create_btn = tk.Button(create_frame, text="Create", font=("Segoe UI", 10, "bold"), bg=ACCENT_BLUE, fg="white", bd=0, padx=15, pady=4, cursor="hand2", command=create_new)
        create_btn.pack(side="right")
        
        # Existing Profiles Frame
        list_frame = tk.LabelFrame(manager_win, text="Switch to Existing Local Account", font=("Segoe UI", 9, "bold"), bg=BG_CARD, fg=FG_MAIN, bd=1, padx=15, pady=10)
        list_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Scrollbar and Listbox
        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side="right", fill="y")
        
        listbox = tk.Listbox(list_frame, font=("Segoe UI", 11), bg=BG_MAIN, fg=FG_MAIN, selectbackground=ACCENT_BLUE, yscrollcommand=scrollbar.set, bd=0, highlightthickness=0)
        listbox.pack(fill="both", expand=True, side="left")
        scrollbar.config(command=listbox.yview)
        
        # Load existing users
        from database import get_all_users
        users = get_all_users()
        for idx, u in enumerate(users):
            listbox.insert(tk.END, u[0])
            if u[0] == self.current_user:
                listbox.selection_set(idx)
                
        def select_profile():
            sel = listbox.curselection()
            if not sel:
                messagebox.showerror("Error", "Please select a profile from the list.")
                return
            name = listbox.get(sel[0])
            self.current_user = name
            self.is_online = False
            self.sidebar.update_user_profile(self.current_user, self.is_online)
            self.load_view("dashboard")
            manager_win.destroy()
            messagebox.showinfo("Profile Loaded", f"Switched to profile '{name}'.")
            
        select_btn = tk.Button(manager_win, text="Switch to Selected Profile", font=("Segoe UI", 11, "bold"), bg=ACCENT_BLUE, fg="white", bd=0, pady=10, cursor="hand2", command=select_profile)
        select_btn.pack(fill="x", padx=20, pady=(0, 20))

    def render_help(self):
        header = tk.Frame(self.content_frame, bg=BG_MAIN)
        header.pack(fill="x", pady=(0, 15))
        
        tk.Label(header, text="Typing Posture & Layout Guides", font=("Segoe UI", 18, "bold"), fg=ACCENT_BLUE, bg=BG_MAIN).pack(anchor="w")
        
        # Large scrollable guide
        scroll_frame = tk.Frame(self.content_frame, bg=BG_CARD, bd=1, relief="solid")
        scroll_frame.pack(fill="both", expand=True)
        
        scroll = tk.Scrollbar(scroll_frame)
        scroll.pack(side="right", fill="y")
        
        text = tk.Text(scroll_frame, font=("Segoe UI", 10), wrap="word", padx=15, pady=15, yscrollcommand=scroll.set, bg=BG_CARD, fg=FG_MAIN, bd=0)
        text.pack(fill="both", expand=True, side="left")
        scroll.config(command=text.yview)
        
        guidelines = """
=== TOUCH TYPING GUIDE ===

Touch typing is the ability to use muscle memory to find keys without using your sense of sight, and with all the ten fingers available.

1. CORRECT POSTURE
   * Sit straight with your spine aligned against the chair.
   * Rest your feet flat on the ground.
   * Position the screen at eye level to prevent neck strain.
   * Keep elbows bent at a 90-degree angle.

2. HOME ROW POSITION (REST YOUR FINGERS HERE)
   * Left pinky on 'A', Left ring on 'S', Left middle on 'D', Left index on 'F'.
   * Right index on 'J', Right middle on 'K', Right ring on 'L', Right pinky on ';'.
   * Both thumbs hover over the 'Space' key.

3. REMINGTON GAIL HINDI KEYBOARD TIPS
   * In Remington GAIL layout, Hindi letters are typed by mapping standard QWERTY keys.
   * The 'd' key types 'क' (Ka).
   * The 'f' key types the 'ि' (i-matra).
   * Shift + 'd' types half-consonant 'क्'.
   * Use the virtual keyboard guide displayed below the typing screen to practice which keys map to what characters.
"""
        text.insert("1.0", guidelines)
        text.config(state="disabled")

    # ==================== LAUNCH TYPING ARENA ====================

    def start_typing_arena(self, title, text, layout, duration_mins, is_exam=False, rules=None, cand_name="Demo Candidate", cand_roll="99214051"):
        self.clear_content_frame()
        
        if is_exam:
            # Hide sidebar for exam lockdown look
            self.sidebar.grid_forget()
            self.grid_columnconfigure(0, weight=0)
            self.grid_columnconfigure(1, weight=1)
            self.content_frame.config(padx=0, pady=0)
        else:
            self.sidebar.grid(row=0, column=0, sticky="nsew")
            self.grid_columnconfigure(0, weight=0)
            self.grid_columnconfigure(1, weight=1)
            self.content_frame.config(padx=20, pady=20)
            
        # Create TypingArena widget
        self.active_test_arena = TypingArenaFrame(
            self.content_frame,
            test_name=title,
            text_content=text,
            layout_name=layout,
            duration_mins=duration_mins,
            is_exam_mode=is_exam,
            exam_rules=rules,
            on_finish_callback=self.render_scorecard,
            cand_name=cand_name,
            cand_roll=cand_roll,
            username=self.current_user
        )
        
        # Load preset parameters from settings manager
        self.active_test_arena.font_size = settings_manager.get("font_size")
        self.active_test_arena.error_sound_enabled = settings_manager.get("error_sound_enabled")
        
        self.active_test_arena.pack(fill="both", expand=True)

    # ==================== RENDER SCORECARD / RESULTS ====================

    def render_scorecard(self, results):
        # Restore sidebar and content frame margins when loading scorecard
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.content_frame.config(padx=20, pady=20)
        
        self.clear_content_frame()
        
        # Results metrics mapping
        title = results["test_name"]
        layout = results["layout"]
        gross = results["gross_wpm"]
        net = results["net_wpm"]
        acc = results["accuracy"]
        bs = results["backspaces"]
        errs = results["errors"]
        strokes = results["strokes"]
        prompt_words = results["prompt_words"]
        typed_words = results["typed_words"]
        word_states = results["word_states"]
        
        # Diagnostic Finger Mapping Specifications
        finger_mappings = {
            "left_pinky": ["q", "a", "z", "1", "!", "A", "Q", "Z", "~", "`"],
            "left_ring": ["w", "s", "x", "2", "@", "W", "S", "X"],
            "left_middle": ["e", "d", "c", "3", "#", "E", "D", "C"],
            "left_index": ["r", "t", "f", "g", "v", "b", "4", "5", "$", "%", "R", "T", "F", "G", "V", "B"],
            "right_index": ["y", "u", "h", "j", "n", "m", "6", "7", "^", "&", "Y", "U", "H", "J", "N", "M"],
            "right_middle": ["i", "k", ",", "<", "8", "*", "I", "K"],
            "right_ring": ["o", "l", ".", ">", "9", "(", "O", "L"],
            "right_pinky": ["p", ";", ":", "/", "?", "0", ")", "-", "_", "=", "+", "[", "]", "{", "}", "\\", "|", "'", "\"", "P"],
        }
        finger_names = {
            "left_pinky": "Left Pinky Finger",
            "left_ring": "Left Ring Finger",
            "left_middle": "Left Middle Finger",
            "left_index": "Left Index Finger",
            "right_index": "Right Index Finger",
            "right_middle": "Right Middle Finger",
            "right_ring": "Right Ring Finger",
            "right_pinky": "Right Pinky Finger",
        }
        
        exam_requirements = {
            "SSC CGL / CHSL Typing Exam": {"speed": 35.0, "accuracy": 93.0},
            "UP Police Computer Operator / ASI (Hindi)": {"speed": 25.0, "accuracy": 85.0},
            "MP CPCT Standard (Hindi)": {"speed": 20.0, "accuracy": 50.0},
            "Rajasthan High Court Strict Exam": {"speed": 30.0, "accuracy": 90.0},
            "Allahabad High Court RO/ARO Test": {"speed": 25.0, "accuracy": 90.0}
        }
        
        # Calculate character mismatches
        char_errors = {}
        for idx in range(min(len(prompt_words), len(typed_words))):
            expected = prompt_words[idx]
            typed = typed_words[idx]
            if expected != typed:
                for char_exp, char_typ in zip(expected, typed):
                    if char_exp != char_typ:
                        char_errors[char_exp] = char_errors.get(char_exp, 0) + 1
                if len(typed) < len(expected):
                    for char_exp in expected[len(typed):]:
                        char_errors[char_exp] = char_errors.get(char_exp, 0) + 1
                        
        sorted_char_errors = sorted(char_errors.items(), key=lambda x: x[1], reverse=True)
        
        finger_errors = {}
        for char, count in sorted_char_errors:
            lower_char = char.lower()
            for finger, keys in finger_mappings.items():
                if lower_char in keys:
                    finger_errors[finger] = finger_errors.get(finger, 0) + count
                    break
        sorted_finger_errors = sorted(finger_errors.items(), key=lambda x: x[1], reverse=True)
        
        # Determine pass/fail & target specifications
        is_official_exam = title in self.exam_database
        req_speed = self.exam_database[title]["speed"] if is_official_exam else 30.0
        req_acc = self.exam_database[title]["accuracy"] if is_official_exam else 90.0
        
        is_pass = net >= req_speed and acc >= req_acc
        
        if is_pass:
            status_text = "PASS 🏆"
            status_bg = "#15803d" # Emerald Green
            status_fg = "white"
        else:
            status_text = "FAIL ❌"
            status_bg = "#b91c1c" # High-contrast Red
            status_fg = "white"
            
        # Compile general advice
        if net >= req_speed and acc >= req_acc:
            advice = "Outstanding performance! You met or exceeded all requirements for this exam. Keep practicing to maintain and build speed further."
        elif net >= req_speed and acc < req_acc:
            advice = f"Your Net Speed ({net} WPM) is sufficient, but your accuracy ({acc}%) fell below the required {req_acc}%. Slow down slightly and prioritize typing correct keys."
        elif net < req_speed and acc >= req_acc:
            advice = f"Your accuracy ({acc}%) is excellent, but your Net Speed ({net} WPM) is below the required {req_speed} WPM. Practice typing words in steady rhythm to build speed."
        else:
            advice = f"Both your Net Speed ({net} WPM) and accuracy ({acc}%) are below the required {req_speed} WPM and {req_acc}% standards. Daily training is recommended."
            
        # Key & Finger diagnostics text
        keys_struggle_text = "None"
        fingers_struggle_text = "None"
        reco_text = "Keep up the good practice!"
        
        if sorted_char_errors:
            top_chars = [char for char, count in sorted_char_errors if char != " "][:4]
            if top_chars:
                keys_struggle_text = ", ".join(f"'{c}'" for c in top_chars)
                
        if sorted_finger_errors:
            top_fingers = [finger_names[finger] for finger, count in sorted_finger_errors][:2]
            if top_fingers:
                fingers_struggle_text = " and ".join(top_fingers)
                reco_text = f"We recommend focusing on exercise lessons that target the keys operated by the {fingers_struggle_text} to improve accuracy."
                
        header = tk.Frame(self.content_frame, bg=BG_MAIN)
        header.pack(fill="x", pady=(0, 15))
        tk.Label(header, text="Detailed Evaluation Scorecard", font=("Segoe UI", 18, "bold"), fg=ACCENT_BLUE, bg=BG_MAIN).pack(anchor="w")
        tk.Label(header, text=f"Test Session: {title} | Keyboard Layout Font: {layout}", font=("Segoe UI", 10), fg="#64748b", bg=BG_MAIN).pack(anchor="w")
        
        # Score grid card
        grid_f = tk.Frame(self.content_frame, bg=BG_CARD, bd=1, relief="solid", padx=20, pady=15)
        grid_f.pack(fill="x", pady=10)
        grid_f.grid_columnconfigure((0, 1, 2, 3, 4), weight=1)
        
        metrics = [
            ("Gross Speed", f"{gross} WPM"),
            ("Net Speed", f"{net} WPM"),
            ("Accuracy", f"{acc}%"),
            ("Backspaces", str(bs)),
            ("Errors Logged", str(errs))
        ]
        
        for idx, (label, val) in enumerate(metrics):
            cell = tk.Frame(grid_f, bg=BG_CARD)
            cell.grid(row=0, column=idx, sticky="nsew")
            
            fg_col = ACCENT_BLUE
            if label == "Net Speed": fg_col = ACCENT_GREEN
            elif label == "Errors Logged" and errs > 0: fg_col = "#ef4444"
            
            tk.Label(cell, text=label, font=("Segoe UI", 9, "bold"), fg="#64748b", bg=BG_CARD).pack()
            tk.Label(cell, text=val, font=("Segoe UI", 16, "bold"), fg=fg_col, bg=BG_CARD).pack(pady=4)
            
        # Diagnostic & Official Status Card
        diag_f = tk.LabelFrame(self.content_frame, text="Official Exam Evaluation & Diagnostic Report", bg=BG_CARD, fg=ACCENT_BLUE, font=("Segoe UI", 10, "bold"), padx=15, pady=12)
        diag_f.pack(fill="x", pady=10)
        
        # Grid inside diagnostic card
        diag_f.grid_columnconfigure(0, weight=1)
        diag_f.grid_columnconfigure(1, weight=2)
        
        # Left Panel: Pass/Fail Status Badge
        status_panel = tk.Frame(diag_f, bg=BG_CARD)
        status_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 20))
        
        # The Badge
        badge_lbl = tk.Label(status_panel, text=status_text, font=("Segoe UI", 14, "bold"), bg=status_bg, fg=status_fg, pady=8, padx=25, relief="flat")
        badge_lbl.pack(pady=5)
        
        # Details below Badge
        details_txt = f"Required Standard:\nSpeed: {req_speed} WPM | Accuracy: {req_acc}%\n\nAchieved Performance:\nSpeed: {net} WPM | Accuracy: {acc}%"
        tk.Label(status_panel, text=details_txt, font=("Segoe UI", 9, "bold"), fg=FG_MAIN, bg=BG_CARD, justify="center").pack(pady=5)
        
        # Right Panel: Diagnostics
        report_panel = tk.Frame(diag_f, bg=BG_CARD)
        report_panel.grid(row=0, column=1, sticky="nsew")
        
        # Section title
        tk.Label(report_panel, text="Diagnostic Feedback Report", font=("Segoe UI", 10, "bold"), fg=ACCENT_BLUE, bg=BG_CARD).pack(anchor="w")
        
        # Feedback paragraph
        tk.Label(report_panel, text=advice, font=("Segoe UI", 9), fg=FG_MAIN, bg=BG_CARD, wraplength=550, justify="left").pack(anchor="w", pady=(4, 8))
        
        # Key/Finger details
        bullets_frame = tk.Frame(report_panel, bg=BG_CARD)
        bullets_frame.pack(fill="x", anchor="w")
        
        tk.Label(bullets_frame, text=f"• Keys needing attention: {keys_struggle_text}", font=("Segoe UI", 9, "bold"), fg="#b91c1c" if sorted_char_errors else "#475569", bg=BG_CARD).pack(anchor="w", pady=1)
        tk.Label(bullets_frame, text=f"• Struggling fingers to focus on: {fingers_struggle_text}", font=("Segoe UI", 9, "bold"), fg="#b91c1c" if sorted_finger_errors else "#475569", bg=BG_CARD).pack(anchor="w", pady=1)
        tk.Label(bullets_frame, text=f"• Practice Recommendation: {reco_text}", font=("Segoe UI", 9, "italic"), fg="#0f3d59", bg=BG_CARD).pack(anchor="w", pady=(4, 0))
            
        # Error analysis list pane (Expected vs Typed side-by-side comparison)
        analysis_f = tk.LabelFrame(self.content_frame, text="Side-by-Side Typo Log & Spelling Error Analysis", bg=BG_CARD, fg=ACCENT_BLUE, font=("Segoe UI", 10, "bold"), padx=10, pady=10)
        analysis_f.pack(fill="both", expand=True, pady=10)
        
        scroll_err = ttk.Scrollbar(analysis_f)
        scroll_err.pack(side="right", fill="y")
        
        # Treeview to show exact mismatches
        err_tree = ttk.Treeview(analysis_f, columns=("Word Index", "Expected Word", "Typed Word", "Status"), show="headings", yscrollcommand=scroll_err.set, height=8)
        err_tree.pack(fill="both", expand=True, side="left")
        scroll_err.config(command=err_tree.yview)
        
        err_tree.heading("Word Index", text="Word #")
        err_tree.heading("Expected Word", text="Original Prompt Word")
        err_tree.heading("Typed Word", text="Your Entered Word")
        err_tree.heading("Status", text="Evaluation State")
        
        err_tree.column("Word Index", width=80, anchor="center")
        err_tree.column("Expected Word", width=250, anchor="w")
        err_tree.column("Typed Word", width=250, anchor="w")
        err_tree.column("Status", width=120, anchor="center")
        
        # Populate mismatch records
        prompt_words = results["prompt_words"]
        typed_words = results["typed_words"]
        word_states = results["word_states"]
        
        for idx in range(max(len(prompt_words), len(typed_words))):
            expected = prompt_words[idx] if idx < len(prompt_words) else "[Extra Word]"
            typed = typed_words[idx] if idx < len(typed_words) else "[Missing / Untyped]"
            state = word_states.get(idx, "pending")
            
            # Show only mistakes or show all? In Soni it lists typos side by side.
            if state == "incorrect" or expected == "[Extra Word]" or typed == "[Missing / Untyped]":
                err_tree.insert("", "end", values=(
                    idx + 1,
                    expected,
                    typed,
                    "❌ Typo" if state == "incorrect" else "⚠️ Omission/Extra"
                ))
                
        # Action Buttons
        btn_panel = tk.Frame(self.content_frame, bg=BG_MAIN)
        btn_panel.pack(fill="x", pady=10)
        
        tk.Button(
            btn_panel, 
            text="Back to Dashboard 🏠", 
            font=("Segoe UI", 10, "bold"), 
            bg="#334155" if ACCENT_BLUE != "#38bdf8" else "#1e293b", 
            fg="white" if ACCENT_BLUE != "#38bdf8" else "#cbd5e1", 
            bd=0, 
            padx=15, 
            pady=6,
            cursor="hand2",
            command=lambda: self.on_view_change("dashboard")
        ).pack(side="left")
        
        tk.Button(
            btn_panel, 
            text="Try Again 🔄", 
            font=("Segoe UI", 10, "bold"), 
            bg=ACCENT_BLUE, 
            fg="white", 
            bd=0, 
            padx=15, 
            pady=6,
            cursor="hand2",
            command=lambda: self.start_typing_arena(results["test_name"], " ".join(results["prompt_words"]), results["layout"], results["duration"] // 60)
        ).pack(side="right")

if __name__ == "__main__":
    app = TypingApp()
    app.mainloop()
