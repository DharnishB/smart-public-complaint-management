"""
Website languages: English (en), Tamil (ta), Hindi (hi).

Every piece of text a citizen sees lives here, once, in all three languages.
- Templates use  {{ t('key') }}
- JavaScript uses  T('key', {name: value})   (the table for the chosen language is sent with the page)
- Server messages (login errors, API errors) use  t('key')
The chosen language is kept in a cookie named "lang" (set by the language buttons).
To add a language: add a column to every entry and a button in templates/_lang.html.
"""
LANGS = ("en", "ta", "hi")
LANG_LABELS = {"en": "English", "ta": "தமிழ்", "hi": "हिन्दी"}

# key: (English, Tamil, Hindi).  {name} = a value filled in at run time.
S = {
    # ---- header / navigation
    "brand": ("Smart Public Complaints", "ஸ்மார்ட் பொது புகார்கள்", "स्मार्ट सार्वजनिक शिकायतें"),
    "portal_citizen": ("Citizen portal", "குடிமக்கள் தளம்", "नागरिक पोर्टल"),
    "tagline": ("Raise • Track • Resolve", "பதிவு • கண்காணிப்பு • தீர்வு", "दर्ज करें • ट्रैक करें • हल करें"),
    "nav_file": ("File complaint", "புகார் பதிவு", "शिकायत दर्ज करें"),
    "nav_mine": ("My complaints", "என் புகார்கள்", "मेरी शिकायतें"),
    "nav_track": ("Track", "கண்காணி", "ट्रैक करें"),
    "logout": ("Log out", "வெளியேறு", "लॉग आउट"),
    "language": ("Language", "மொழி", "भाषा"),

    # ---- home page
    "home_title": ("Choose your portal", "உங்கள் தளத்தைத் தேர்ந்தெடுக்கவும்", "अपना पोर्टल चुनें"),
    "home_sub": ("Citizens report civic problems and follow them live. Officials see every complaint ranked by AI danger score and update its status.",
                 "குடிமக்கள் பொதுப் பிரச்சினைகளைப் புகாரளித்து, அவற்றின் நிலையை நேரலையில் பின்தொடரலாம். அதிகாரிகள் ஒவ்வொரு புகாரையும் AI அபாய மதிப்பெண் வரிசையில் பார்த்து, அதன் நிலையைப் புதுப்பிக்கிறார்கள்.",
                 "नागरिक सार्वजनिक समस्याओं की शिकायत करते हैं और उनकी स्थिति लाइव देखते हैं। अधिकारी हर शिकायत को AI खतरा स्कोर के क्रम में देखते हैं और उसकी स्थिति अपडेट करते हैं।"),
    "home_cit_1": ("Report in English, Tamil or Hindi, by text, voice or photo",
                   "ஆங்கிலம், தமிழ் அல்லது இந்தியில் எழுத்து, குரல் அல்லது புகைப்படம் மூலம் புகாரளிக்கலாம்",
                   "अंग्रेज़ी, तमिल या हिंदी में लिखकर, बोलकर या फ़ोटो से शिकायत करें"),
    "home_cit_2": ("AI scores the danger before you submit", "நீங்கள் சமர்ப்பிக்கும் முன்பே AI அபாயத்தை மதிப்பிடுகிறது", "जमा करने से पहले ही AI खतरे का स्कोर बताता है"),
    "home_cit_3": ("Track every complaint live", "ஒவ்வொரு புகாரையும் நேரலையில் கண்காணிக்கலாம்", "हर शिकायत को लाइव ट्रैक करें"),
    "home_adm_title": ("Officials portal", "அதிகாரிகள் தளம்", "अधिकारी पोर्टल"),
    "home_adm_1": ("Priority queue ranked by danger, not arrival order", "வந்த வரிசையில் அல்ல, அபாய அளவின்படி வரிசைப்படுத்தப்பட்ட புகார்கள்", "आने के क्रम से नहीं, खतरे के हिसाब से प्राथमिकता सूची"),
    "home_adm_2": ("Duplicate reports merged into one ticket", "ஒரே பிரச்சினைக்கான பல புகார்கள் ஒன்றாக இணைக்கப்படும்", "एक ही समस्या की कई शिकायतें एक टिकट में जुड़ जाती हैं"),
    "home_adm_3": ("Analytics: hotspots, fix times, trends", "பகுப்பாய்வு: அதிக புகார் பகுதிகள், சரிசெய்யும் நேரம், போக்குகள்", "विश्लेषण: हॉटस्पॉट, सुधार का समय, रुझान"),

    # ---- login / register
    "citizen_login": ("Citizen login", "குடிமக்கள் உள்நுழைவு", "नागरिक लॉगिन"),
    "admin_login": ("Admin login", "நிர்வாகி உள்நுழைவு", "एडमिन लॉगिन"),
    "admin_console": ("Officials' admin console", "அதிகாரிகளின் நிர்வாகப் பலகை", "अधिकारियों का एडमिन कंसोल"),
    "create_account": ("Create account", "கணக்கை உருவாக்கு", "खाता बनाएं"),
    "login_ident": ("Email or phone number", "மின்னஞ்சல் அல்லது தொலைபேசி எண்", "ईमेल या फ़ोन नंबर"),
    "password": ("Password", "கடவுச்சொல்", "पासवर्ड"),
    "login_btn": ("Log in", "உள்நுழை", "लॉग इन करें"),
    "link_create": ("Create an account", "புதிய கணக்கை உருவாக்கவும்", "नया खाता बनाएं"),
    "link_official": ("Official? Admin login", "அதிகாரியா? நிர்வாகி உள்நுழைவு", "अधिकारी हैं? एडमिन लॉगिन"),
    "link_home": ("Home", "முகப்பு", "होम"),
    "demo_account": ("Demo account", "டெமோ கணக்கு", "डेमो खाता"),
    "full_name": ("Full name", "முழுப் பெயர்", "पूरा नाम"),
    "email": ("Email", "மின்னஞ்சல்", "ईमेल"),
    "phone_opt": ("Phone (10 digits, optional)", "தொலைபேசி (10 இலக்கங்கள், விருப்பத்தேர்வு)", "फ़ोन (10 अंक, वैकल्पिक)"),
    "confirm": ("Confirm", "உறுதிப்படுத்து", "पुष्टि करें"),
    "already": ("Already registered? Log in", "ஏற்கனவே பதிவு செய்துள்ளீர்களா? உள்நுழையவும்", "पहले से पंजीकृत हैं? लॉग इन करें"),

    # ---- server messages
    "err_login": ("Wrong email/phone or password.", "மின்னஞ்சல்/தொலைபேசி அல்லது கடவுச்சொல் தவறு.", "ईमेल/फ़ोन या पासवर्ड गलत है।"),
    "err_name_email": ("Please enter your name and a valid email.", "உங்கள் பெயரையும் சரியான மின்னஞ்சலையும் உள்ளிடவும்.", "कृपया अपना नाम और सही ईमेल दर्ज करें।"),
    "err_phone": ("Phone number must be 10 digits.", "தொலைபேசி எண் 10 இலக்கங்களாக இருக்க வேண்டும்.", "फ़ोन नंबर 10 अंकों का होना चाहिए।"),
    "err_pw_len": ("Password must be at least 6 characters.", "கடவுச்சொல் குறைந்தது 6 எழுத்துகள் இருக்க வேண்டும்.", "पासवर्ड कम से कम 6 अक्षरों का होना चाहिए।"),
    "err_pw_match": ("The two passwords do not match.", "இரண்டு கடவுச்சொற்களும் பொருந்தவில்லை.", "दोनों पासवर्ड मेल नहीं खाते।"),
    "err_exists": ("An account with this email or phone already exists.", "இந்த மின்னஞ்சல் அல்லது தொலைபேசியுடன் ஏற்கனவே ஒரு கணக்கு உள்ளது.", "इस ईमेल या फ़ोन से पहले से एक खाता मौजूद है।"),
    "err_text": ("Please describe the problem (at least 5 characters).", "பிரச்சினையை விவரிக்கவும் (குறைந்தது 5 எழுத்துகள்).", "कृपया समस्या लिखें (कम से कम 5 अक्षर)।"),
    "err_area": ("Please choose a valid area.", "சரியான பகுதியைத் தேர்ந்தெடுக்கவும்.", "कृपया सही क्षेत्र चुनें।"),
    "err_street": ("Please enter the street name or a landmark.", "தெருவின் பெயர் அல்லது அடையாள இடத்தை உள்ளிடவும்.", "कृपया गली का नाम या पास का कोई स्थान लिखें।"),
    "err_photo_type": ("Photo must be JPG, PNG, WEBP or GIF.", "புகைப்படம் JPG, PNG, WEBP அல்லது GIF வடிவில் இருக்க வேண்டும்.", "फ़ोटो JPG, PNG, WEBP या GIF होनी चाहिए।"),
    "err_photo_big": ("Photo is too large (max 5 MB).", "புகைப்படம் மிகப் பெரியது (அதிகபட்சம் 5 MB).", "फ़ोटो बहुत बड़ी है (अधिकतम 5 MB)।"),
    "err_not_found": ("No complaint found with that number.", "அந்த எண்ணில் புகார் எதுவும் இல்லை.", "इस नंबर की कोई शिकायत नहीं मिली।"),
    "err_login_again": ("Please log in.", "உள்நுழையவும்.", "कृपया लॉग इन करें।"),
    "err_not_allowed": ("Not allowed for this account.", "இந்தக் கணக்கிற்கு அனுமதி இல்லை.", "इस खाते के लिए अनुमति नहीं है।"),
    "err_resub_only": ("Only complaints returned as invalid can be resubmitted.", "செல்லாதது எனத் திருப்பி அனுப்பப்பட்ட புகார்களை மட்டுமே மீண்டும் சமர்ப்பிக்க முடியும்.", "केवल अमान्य बताकर लौटाई गई शिकायतें ही दोबारा जमा की जा सकती हैं।"),
    "err_resub_need": ("Attach a new photo, or choose to submit without a photo.", "புதிய புகைப்படத்தை இணைக்கவும், அல்லது புகைப்படம் இல்லாமல் சமர்ப்பிக்கவும்.", "नई फ़ोटो लगाएं, या बिना फ़ोटो के जमा करें।"),
    "err_no_rec": ("No recording received.", "பதிவு எதுவும் வரவில்லை.", "कोई रिकॉर्डिंग नहीं मिली।"),
    "err_generic": ("Something went wrong. Please try again.", "ஏதோ தவறு நடந்தது. மீண்டும் முயற்சிக்கவும்.", "कुछ गलत हो गया। कृपया फिर से कोशिश करें।"),
    "sp_short": ("The recording is too short. Hold the button and speak for a few seconds.", "பதிவு மிகவும் குறுகியது. சில விநாடிகள் பேசவும்.", "रिकॉर्डिंग बहुत छोटी है। कुछ सेकंड बोलें।"),
    "sp_none": ("No speech was heard. Speak closer to the microphone and try again.", "பேச்சு கேட்கவில்லை. மைக்ரோஃபோனுக்கு அருகில் பேசி மீண்டும் முயற்சிக்கவும்.", "कोई आवाज़ सुनाई नहीं दी। माइक्रोफ़ोन के पास बोलकर फिर कोशिश करें।"),
    "sp_slow": ("ElevenLabs took too long. Try a shorter recording.", "ElevenLabs அதிக நேரம் எடுத்தது. சிறிய பதிவை முயற்சிக்கவும்.", "ElevenLabs ने बहुत समय लिया। छोटी रिकॉर्डिंग आज़माएं।"),
    "sp_offline": ("Cannot reach ElevenLabs. Check the internet connection.", "ElevenLabs-ஐ அணுக முடியவில்லை. இணைய இணைப்பைச் சரிபார்க்கவும்.", "ElevenLabs से संपर्क नहीं हो पा रहा। इंटरनेट कनेक्शन जांचें।"),

    # ---- file a complaint
    "file_title": ("File a complaint", "புகார் பதிவு செய்யுங்கள்", "शिकायत दर्ज करें"),
    "file_sub": ("Type or speak in English, Tamil or Hindi. The AI reads it, picks the department and scores the danger before you submit.",
                 "ஆங்கிலம், தமிழ் அல்லது இந்தியில் எழுதுங்கள் அல்லது பேசுங்கள். AI அதைப் படித்து, உரிய துறையைத் தேர்ந்தெடுத்து, நீங்கள் சமர்ப்பிக்கும் முன்பே அபாய அளவை மதிப்பிடுகிறது.",
                 "अंग्रेज़ी, तमिल या हिंदी में लिखें या बोलें। AI इसे पढ़कर सही विभाग चुनता है और जमा करने से पहले खतरे का स्कोर बताता है।"),
    "flow1": ("Submit", "சமர்ப்பி", "जमा करें"), "flow1d": ("Describe, add photo & location", "விவரம், புகைப்படம், இடம்", "विवरण, फ़ोटो और स्थान"),
    "flow2": ("Track", "கண்காணி", "ट्रैक करें"), "flow2d": ("Follow progress live", "முன்னேற்றத்தை நேரலையில் பாருங்கள்", "प्रगति लाइव देखें"),
    "flow3": ("AI Analysis", "AI பகுப்பாய்வு", "AI विश्लेषण"), "flow3d": ("Category & urgency", "வகை மற்றும் அவசரம்", "श्रेणी और तात्कालिकता"),
    "flow4": ("Notify", "அறிவிப்பு", "सूचना"), "flow4d": ("Alert on each update", "ஒவ்வொரு மாற்றத்திற்கும் தகவல்", "हर अपडेट पर सूचना"),
    "flow5": ("Resolve", "தீர்வு", "समाधान"), "flow5d": ("Fix verified & logged", "சரிசெய்தல் உறுதிசெய்யப்பட்டுப் பதிவாகும்", "सुधार की पुष्टि और रिकॉर्ड"),
    "q_problem": ("What is the problem?", "பிரச்சினை என்ன?", "समस्या क्या है?"),
    "ph_problem": ("e.g. Live wire fallen on the road, very dangerous", "எ.கா. மின் கம்பி சாலையில் அறுந்து கிடக்கிறது, மிகவும் ஆபத்தானது", "जैसे: बिजली का तार सड़क पर गिरा है, बहुत खतरनाक है"),
    "speak": ("● Speak", "● பேசுங்கள்", "● बोलें"),
    "stop": ("■ Stop", "■ நிறுத்து", "■ रोकें"),
    "mic_hint": ("Speak in Tamil, English or Hindi. The language is detected automatically (ElevenLabs).",
                 "தமிழ், ஆங்கிலம் அல்லது இந்தியில் பேசுங்கள். மொழி தானாகவே கண்டறியப்படும் (ElevenLabs).",
                 "तमिल, अंग्रेज़ी या हिंदी में बोलें। भाषा अपने आप पहचानी जाएगी (ElevenLabs)।"),
    "try": ("Try:", "முயற்சிக்க:", "आज़माएं:"),
    "where": ("Where is the problem?", "பிரச்சினை எங்கே உள்ளது?", "समस्या कहाँ है?"),
    "street_label": ("Street name or landmark", "தெருவின் பெயர் அல்லது அடையாள இடம்", "गली का नाम या पास का कोई स्थान"),
    "ph_street": ("e.g. Cross Cut Road, near Gandhipuram bus stand", "எ.கா. கிராஸ் கட் சாலை, காந்திபுரம் பேருந்து நிலையம் அருகில்", "जैसे: क्रॉस कट रोड, गांधीपुरम बस स्टैंड के पास"),
    "area": ("Area", "பகுதி", "क्षेत्र"),
    "close_to": ("Close to", "அருகில் உள்ளது", "पास में"),
    "zone_note": ("Zone: {zone} (set automatically from the area)", "மண்டலம்: {zone} (பகுதியிலிருந்து தானாக அமைக்கப்பட்டது)", "ज़ोन: {zone} (क्षेत्र से अपने आप तय)"),
    "gps_btn": ("Pin my exact location with GPS (optional)", "GPS மூலம் என் சரியான இடத்தைக் குறி (விருப்பத்தேர்வு)", "GPS से मेरी सही जगह चिह्नित करें (वैकल्पिक)"),
    "gps_update": ("Update GPS pin", "GPS குறியைப் புதுப்பி", "GPS पिन अपडेट करें"),
    "gps_remove": ("Remove pin", "குறியை நீக்கு", "पिन हटाएं"),
    "gps_skip": ("Skip this if you are not at the spot. Officials will use the street and area.",
                 "நீங்கள் அந்த இடத்தில் இல்லையென்றால் இதைத் தவிர்க்கலாம். அதிகாரிகள் தெரு மற்றும் பகுதியைப் பயன்படுத்துவார்கள்.",
                 "अगर आप उस जगह पर नहीं हैं तो इसे छोड़ दें। अधिकारी गली और क्षेत्र का उपयोग करेंगे।"),
    "gps_pinned": ("Pinned{acc}. Nearest area: {area}, {zone} zone. Drag the pin or tap the map to adjust.",
                   "குறிக்கப்பட்டது{acc}. அருகிலுள்ள பகுதி: {area}, {zone} மண்டலம். சரிசெய்ய குறியை இழுக்கவும் அல்லது வரைபடத்தில் தட்டவும்.",
                   "पिन लगाया गया{acc}। नज़दीकी क्षेत्र: {area}, {zone} ज़ोन। ठीक करने के लिए पिन खींचें या नक्शे पर टैप करें।"),
    "gps_far": ("Pinned{acc}, but you are {km} km from the nearest listed area. Choose the closest area above; the exact pin is still sent.",
                "குறிக்கப்பட்டது{acc}, ஆனால் பட்டியலில் உள்ள அருகிலுள்ள பகுதியிலிருந்து {km} கி.மீ தொலைவில் உள்ளீர்கள். மேலே அருகிலுள்ள பகுதியைத் தேர்ந்தெடுக்கவும்; சரியான குறி அனுப்பப்படும்.",
                "पिन लगाया गया{acc}, लेकिन आप सूची के सबसे नज़दीकी क्षेत्र से {km} किमी दूर हैं। ऊपर सबसे नज़दीकी क्षेत्र चुनें; सही पिन फिर भी भेजा जाएगा।"),
    "gps_offline": ("(Map preview needs internet. Pin saved: {lat}, {lon})", "(வரைபடம் காட்ட இணையம் தேவை. குறி சேமிக்கப்பட்டது: {lat}, {lon})", "(नक्शा दिखाने के लिए इंटरनेट चाहिए। पिन सहेजा गया: {lat}, {lon})"),
    "gps_no_browser": ("This browser cannot share location.", "இந்த உலாவியால் இருப்பிடத்தைப் பகிர முடியாது.", "यह ब्राउज़र स्थान साझा नहीं कर सकता।"),
    "gps_insecure": ("GPS only works on this PC (127.0.0.1) or over HTTPS. Use the street and area instead.",
                     "GPS இந்தக் கணினியில் (127.0.0.1) அல்லது HTTPS-இல் மட்டுமே வேலை செய்யும். தெரு மற்றும் பகுதியைப் பயன்படுத்தவும்.",
                     "GPS केवल इसी कंप्यूटर (127.0.0.1) या HTTPS पर काम करता है। गली और क्षेत्र का उपयोग करें।"),
    "gps_finding": ("Finding your location… allow location access if the browser asks.", "உங்கள் இருப்பிடத்தைத் தேடுகிறது… உலாவி கேட்டால் அனுமதி வழங்கவும்.", "आपकी जगह खोजी जा रही है… ब्राउज़र पूछे तो अनुमति दें।"),
    "gps_denied": ("Location permission was denied. You can still submit with the street and area.", "இருப்பிட அனுமதி மறுக்கப்பட்டது. தெரு மற்றும் பகுதியுடன் சமர்ப்பிக்கலாம்.", "स्थान की अनुमति नहीं मिली। आप गली और क्षेत्र के साथ जमा कर सकते हैं।"),
    "gps_timeout": ("GPS took too long. Try again outdoors, or submit with the street and area.", "GPS அதிக நேரம் எடுத்தது. வெளியில் சென்று மீண்டும் முயற்சிக்கவும், அல்லது தெரு மற்றும் பகுதியுடன் சமர்ப்பிக்கவும்.", "GPS में बहुत समय लगा। बाहर जाकर फिर कोशिश करें, या गली और क्षेत्र के साथ जमा करें।"),
    "gps_unavail": ("Location is not available right now. Submit with the street and area.", "இப்போது இருப்பிடம் கிடைக்கவில்லை. தெரு மற்றும் பகுதியுடன் சமர்ப்பிக்கவும்.", "अभी स्थान उपलब्ध नहीं है। गली और क्षेत्र के साथ जमा करें।"),
    "change_photo": ("Tap to change the photo", "புகைப்படத்தை மாற்றத் தட்டவும்", "फ़ोटो बदलने के लिए टैप करें"),
    "add_photo": ("Tap to add a photo", "புகைப்படம் சேர்க்கத் தட்டவும்", "फ़ोटो जोड़ने के लिए टैप करें"),
    "photo_label": ("Photo (optional)", "புகைப்படம் (விருப்பத்தேர்வு)", "फ़ोटो (वैकल्पिक)"),
    "photo_hint": ("AI checks that the photo shows the problem you describe. A photo that does not match sends the complaint back to you as invalid.",
                   "நீங்கள் விவரிக்கும் பிரச்சினையைப் புகைப்படம் காட்டுகிறதா என்று AI சரிபார்க்கும். பொருந்தாத புகைப்படம் இருந்தால், புகார் செல்லாதது எனத் திருப்பி அனுப்பப்படும்.",
                   "AI जांचता है कि फ़ोटो में आपकी बताई समस्या दिख रही है या नहीं। फ़ोटो मेल न खाए तो शिकायत अमान्य बताकर आपको लौटा दी जाती है।"),
    "submit": ("Submit complaint", "புகாரைச் சமர்ப்பி", "शिकायत जमा करें"),
    "submitting": ("Submitting…", "சமர்ப்பிக்கிறது…", "जमा हो रही है…"),
    "checking_photo": ("Checking photo with AI…", "AI புகைப்படத்தைச் சரிபார்க்கிறது…", "AI फ़ोटो की जांच कर रहा है…"),

    # ---- AI verdict card
    "v_title": ("AI VERDICT", "AI முடிவு", "AI निर्णय"),
    "v_wait": ("Waiting for text", "உரைக்காகக் காத்திருக்கிறது", "टेक्स्ट का इंतज़ार"),
    "v_start": ("Start typing or speaking. The score updates live.", "எழுதவோ பேசவோ தொடங்குங்கள். மதிப்பெண் உடனுக்குடன் மாறும்.", "लिखना या बोलना शुरू करें। स्कोर तुरंत अपडेट होगा।"),
    "within_hrs": ("within {h} hrs", "{h} மணி நேரத்திற்குள்", "{h} घंटे के भीतर"),
    "score_of": ("danger score out of 100", "100-க்கு அபாய மதிப்பெண்", "100 में से खतरा स्कोर"),
    "category": ("Category", "வகை", "श्रेणी"),
    "sent_to": ("Sent to", "அனுப்பப்படும் துறை", "भेजा जाएगा"),
    "signal": ("Signal words", "முக்கியச் சொற்கள்", "संकेत शब्द"),
    "none_found": ("none found", "எதுவும் இல்லை", "कोई नहीं"),
    "what_says": ("What it says", "புகாரின் உள்ளடக்கம்", "शिकायत का विषय"),
    "near_x": ("Near {place}", "{place} அருகில்", "{place} के पास"),
    "near_nothing": ("Nothing nearby", "அருகில் எதுவும் இல்லை", "पास में कुछ नहीं"),
    "other_reports": ("Other reports", "பிற புகார்கள்", "अन्य शिकायतें"),
    "dup": ("Possible duplicate. {id} {where} looks like the same issue ({n} reports). Submitting merges into that ticket and raises its priority.",
            "இது ஏற்கனவே உள்ள புகாராக இருக்கலாம். {where} உள்ள {id} அதே பிரச்சினை போலத் தெரிகிறது ({n} புகார்கள்). சமர்ப்பித்தால் அந்தப் புகாருடன் இணைக்கப்பட்டு அதன் முன்னுரிமை அதிகரிக்கும்.",
            "संभावित दोहराव। {where} {id} वही समस्या लगती है ({n} शिकायतें)। जमा करने पर यह उसी टिकट में जुड़ेगी और उसकी प्राथमिकता बढ़ेगी।"),
    "dup_pin": ("close to your pin", "உங்கள் குறிக்கு அருகில்", "आपके पिन के पास"),
    "dup_area": ("in {area}", "{area} பகுதியில்", "{area} में"),

    # ---- voice
    "rec_unsupported": ("This browser cannot record audio. Use Chrome or Edge.", "இந்த உலாவியால் ஒலிப்பதிவு செய்ய முடியாது. Chrome அல்லது Edge பயன்படுத்தவும்.", "यह ब्राउज़र आवाज़ रिकॉर्ड नहीं कर सकता। Chrome या Edge इस्तेमाल करें।"),
    "mic_denied": ("Microphone permission was denied. Allow it in the address bar, then try again.", "மைக்ரோஃபோன் அனுமதி மறுக்கப்பட்டது. முகவரிப் பட்டியில் அனுமதித்து மீண்டும் முயற்சிக்கவும்.", "माइक्रोफ़ोन की अनुमति नहीं मिली। एड्रेस बार में अनुमति देकर फिर कोशिश करें।"),
    "transcribing": ("Transcribing with ElevenLabs…", "ElevenLabs மூலம் உரையாக மாற்றுகிறது…", "ElevenLabs से टेक्स्ट में बदला जा रहा है…"),
    "detected": ("Detected language: {lang}{conf}. Transcribed by ElevenLabs. Check the text, then submit.",
                 "கண்டறியப்பட்ட மொழி: {lang}{conf}. ElevenLabs மூலம் உரையாக மாற்றப்பட்டது. உரையைச் சரிபார்த்துச் சமர்ப்பிக்கவும்.",
                 "पहचानी गई भाषा: {lang}{conf}। ElevenLabs द्वारा टेक्स्ट बनाया गया। टेक्स्ट जांचकर जमा करें।"),
    "conf_sure": (" ({p}% sure)", " ({p}% உறுதி)", " ({p}% निश्चित)"),
    "unknown": ("unknown", "தெரியவில்லை", "अज्ञात"),
    "recording": ("Recording… speak now, then press Stop (max 60 s).", "பதிவாகிறது… இப்போது பேசுங்கள், பிறகு நிறுத்து அழுத்தவும் (அதிகபட்சம் 60 வி).", "रिकॉर्डिंग चालू… अब बोलें, फिर रोकें दबाएं (अधिकतम 60 सेकंड)।"),
    "voice_needs": ("Voice input needs Chrome or Edge.", "குரல் உள்ளீட்டுக்கு Chrome அல்லது Edge தேவை.", "आवाज़ से लिखने के लिए Chrome या Edge चाहिए।"),
    "voice_error": ("Voice error: {e}", "குரல் பிழை: {e}", "आवाज़ त्रुटि: {e}"),
    "listening": ("Listening…", "கேட்கிறது…", "सुन रहा है…"),
    "voice_na": ("Voice is not available here.", "இங்கே குரல் வசதி இல்லை.", "यहाँ आवाज़ सुविधा उपलब्ध नहीं है।"),

    # ---- after submitting
    "ok_registered": ("Complaint {id} registered. {prio} priority, sent to {dept}.", "புகார் {id} பதிவு செய்யப்பட்டது. முன்னுரிமை: {prio}. அனுப்பப்பட்ட துறை: {dept}.", "शिकायत {id} दर्ज हो गई। प्राथमिकता: {prio}, भेजी गई: {dept}।"),
    "merged": ("Merged with {id}: this issue now has {n} reports, so its priority went up.", "{id} உடன் இணைக்கப்பட்டது: இந்தப் பிரச்சினைக்கு இப்போது {n} புகார்கள் உள்ளன, எனவே முன்னுரிமை அதிகரித்தது.", "{id} के साथ जोड़ी गई: इस समस्या की अब {n} शिकायतें हैं, इसलिए प्राथमिकता बढ़ गई।"),
    "photo_ok": ("Photo verified by AI.", "AI புகைப்படத்தை உறுதிசெய்தது.", "AI ने फ़ोटो की पुष्टि की।"),
    "photo_unchecked": ("Photo not checked:", "புகைப்படம் சரிபார்க்கப்படவில்லை:", "फ़ोटो की जांच नहीं हुई:"),
    "track_it": ("Track it →", "கண்காணிக்க →", "ट्रैक करें →"),
    "returned_msg": ("Complaint {id} was returned: invalid photo attached.", "புகார் {id} திருப்பி அனுப்பப்பட்டது: பொருந்தாத புகைப்படம் இணைக்கப்பட்டுள்ளது.", "शिकायत {id} लौटा दी गई: अमान्य फ़ोटो लगाई गई है।"),
    "fix_link": ("Attach a correct photo or submit without it →", "சரியான புகைப்படத்தை இணைக்கவும் அல்லது புகைப்படம் இல்லாமல் சமர்ப்பிக்கவும் →", "सही फ़ोटो लगाएं या बिना फ़ोटो के जमा करें →"),
    "note_saw": ("AI saw: {x}", "AI கண்டது: {x}", "AI ने देखा: {x}"),
    "note_mismatch": ("Photo does not show the reported problem.", "புகைப்படம் புகாரளிக்கப்பட்ட பிரச்சினையைக் காட்டவில்லை.", "फ़ोटो में बताई गई समस्या नहीं दिखती।"),
    "note_busy": ("Photo AI is busy right now. Officials will check the photo.", "புகைப்பட AI இப்போது பரபரப்பாக உள்ளது. அதிகாரிகள் புகைப்படத்தைச் சரிபார்ப்பார்கள்.", "फ़ोटो AI अभी व्यस्त है। अधिकारी फ़ोटो की जांच करेंगे।"),
    "note_off": ("Photo AI is off. Officials will check the photo.", "புகைப்பட AI இயக்கத்தில் இல்லை. அதிகாரிகள் புகைப்படத்தைச் சரிபார்ப்பார்கள்.", "फ़ोटो AI बंद है। अधिकारी फ़ोटो की जांच करेंगे।"),
    "note_err": ("Photo AI could not check the photo. Officials will check it.", "புகைப்பட AI-ஆல் சரிபார்க்க முடியவில்லை. அதிகாரிகள் சரிபார்ப்பார்கள்.", "फ़ोटो AI जांच नहीं कर सका। अधिकारी जांच करेंगे।"),

    # ---- my complaints
    "mine_title": ("My Complaints", "என் புகார்கள்", "मेरी शिकायतें"),
    "mine_sub": ("Every complaint you have filed. Tap one to see its live status.", "நீங்கள் பதிவு செய்த அனைத்துப் புகார்களும். நேரலை நிலையைப் பார்க்க ஒன்றைத் தட்டவும்.", "आपकी दर्ज सभी शिकायतें। लाइव स्थिति देखने के लिए किसी एक पर टैप करें।"),
    "tick1": ("File a new complaint in minutes", "சில நிமிடங்களில் புதிய புகாரைப் பதிவு செய்யுங்கள்", "मिनटों में नई शिकायत दर्ज करें"),
    "tick2": ("Upload photo and location", "புகைப்படம் மற்றும் இருப்பிடத்தைப் பதிவேற்றுங்கள்", "फ़ोटो और स्थान अपलोड करें"),
    "tick3": ("Live status for every complaint", "ஒவ்வொரு புகாருக்கும் நேரலை நிலை", "हर शिकायत की लाइव स्थिति"),
    "tick4": ("Instant notifications on updates", "மாற்றங்களுக்கு உடனடி அறிவிப்புகள்", "हर अपडेट पर तुरंत सूचना"),
    "new_complaint": ("File a new complaint", "புதிய புகார் பதிவு", "नई शिकायत दर्ज करें"),
    "none_yet": ("You have not filed any complaints yet.", "நீங்கள் இதுவரை எந்தப் புகாரும் பதிவு செய்யவில்லை.", "आपने अभी तक कोई शिकायत दर्ज नहीं की है।"),
    "tap_fix": ("Invalid photo attached: tap to fix", "பொருந்தாத புகைப்படம்: சரிசெய்யத் தட்டவும்", "अमान्य फ़ोटो: ठीक करने के लिए टैप करें"),

    # ---- tracking
    "track_title": ("Live Complaint Tracking", "புகாரின் நேரலைக் கண்காணிப்பு", "शिकायत की लाइव ट्रैकिंग"),
    "track_sub": ("Enter a complaint number, for example PG-2026-0412.", "புகார் எண்ணை உள்ளிடவும், எ.கா. PG-2026-0412.", "शिकायत नंबर दर्ज करें, जैसे PG-2026-0412।"),
    "complaint_no": ("Complaint #{id}", "புகார் #{id}", "शिकायत #{id}"),
    "priority": ("Priority", "முன்னுரிமை", "प्राथमिकता"),
    "street": ("Street", "தெரு", "गली"),
    "location": ("Location", "இருப்பிடம்", "स्थान"),
    "department": ("Department", "துறை", "विभाग"),
    "photo": ("Photo", "புகைப்படம்", "फ़ोटो"),
    "reports": ("Reports", "புகார்கள்", "शिकायतें"),
    "citizens_n": ("{n} citizen(s)", "{n} குடிமக்கள்", "{n} नागरिक"),
    "resolved_l": ("Resolved", "தீர்க்கப்பட்டது", "हल हुई"),
    "deadline": ("Deadline", "காலக்கெடு", "समय-सीमा"),
    "on_hold": ("On hold until resubmitted", "மீண்டும் சமர்ப்பிக்கும் வரை நிறுத்தி வைக்கப்பட்டுள்ளது", "दोबारा जमा होने तक रुकी हुई"),
    "hrs_left": ("{h} hrs left", "{h} மணி நேரம் உள்ளது", "{h} घंटे बाकी"),
    "overdue": ("Overdue by {h} hrs — escalated", "{h} மணி நேரம் தாமதம் — உயர் அதிகாரிக்கு அனுப்பப்பட்டது", "{h} घंटे की देरी — वरिष्ठ अधिकारी को भेजी गई"),
    "area_zone": ("{area} ({zone} zone)", "{area} ({zone} மண்டலம்)", "{area} ({zone} ज़ोन)"),
    "loc_gps": ("GPS pin{acc}", "GPS குறி{acc}", "GPS पिन{acc}"),
    "open_maps": ("Open in Google Maps", "Google Maps-இல் திற", "Google Maps में खोलें"),
    "loc_approx": ("Approximate (area only)", "தோராயமானது (பகுதி மட்டும்)", "अनुमानित (केवल क्षेत्र)"),
    "ph_verified": ("Verified by AI", "AI உறுதிசெய்தது", "AI द्वारा सत्यापित"),
    "ph_rejected": ("Rejected", "நிராகரிக்கப்பட்டது", "अस्वीकृत"),
    "ph_unchecked": ("Not checked", "சரிபார்க்கப்படவில்லை", "जांच नहीं हुई"),
    "notifications": ("Notifications", "அறிவிப்புகள்", "सूचनाएं"),
    "n_Submitted": ("Your complaint {id} has been received.", "உங்கள் புகார் {id} பெறப்பட்டது.", "आपकी शिकायत {id} प्राप्त हो गई है।"),
    "n_Under Review": ("An official is reviewing your complaint.", "ஒரு அதிகாரி உங்கள் புகாரைப் பரிசீலிக்கிறார்.", "एक अधिकारी आपकी शिकायत की समीक्षा कर रहे हैं।"),
    "n_Assigned": ("Assigned to {dept}, {area}.", "{area}, {dept}-க்கு ஒதுக்கப்பட்டது.", "{area} में {dept} को सौंपी गई।"),
    "n_In Progress": ("Work has started on site.", "இடத்தில் பணி தொடங்கியுள்ளது.", "मौके पर काम शुरू हो गया है।"),
    "n_Resolved": ("Fixed. Please confirm, or file again if the problem remains.", "சரிசெய்யப்பட்டது. உறுதிப்படுத்தவும்; பிரச்சினை தொடர்ந்தால் மீண்டும் புகாரளிக்கவும்.", "ठीक कर दिया गया। कृपया पुष्टि करें, या समस्या बनी रहे तो फिर से शिकायत करें।"),
    "n_Invalid": ("Returned: the attached photo does not show the reported problem.", "திருப்பி அனுப்பப்பட்டது: இணைக்கப்பட்ட புகைப்படம் புகாரளிக்கப்பட்ட பிரச்சினையைக் காட்டவில்லை.", "लौटाई गई: लगाई गई फ़ोटो में बताई गई समस्या नहीं दिखती।"),
    "ret_title": ("Returned: invalid photo attached", "திருப்பி அனுப்பப்பட்டது: பொருந்தாத புகைப்படம்", "लौटाई गई: अमान्य फ़ोटो"),
    "ret_default": ("The photo does not match the complaint.", "புகைப்படம் புகாருடன் பொருந்தவில்லை.", "फ़ोटो शिकायत से मेल नहीं खाती।"),
    "ret_help": ("Attach a photo that clearly shows the problem, or submit without a photo. The complaint then goes back into the officials' queue.",
                 "பிரச்சினையைத் தெளிவாகக் காட்டும் புகைப்படத்தை இணைக்கவும், அல்லது புகைப்படம் இல்லாமல் சமர்ப்பிக்கவும். பின்னர் புகார் அதிகாரிகளின் வரிசைக்குத் திரும்பும்.",
                 "ऐसी फ़ोटो लगाएं जिसमें समस्या साफ़ दिखे, या बिना फ़ोटो के जमा करें। फिर शिकायत अधिकारियों की कतार में वापस चली जाएगी।"),
    "resub_photo": ("Resubmit with new photo", "புதிய புகைப்படத்துடன் மீண்டும் சமர்ப்பி", "नई फ़ोटो के साथ दोबारा जमा करें"),
    "resub_nophoto": ("Submit without photo", "புகைப்படம் இல்லாமல் சமர்ப்பி", "बिना फ़ोटो के जमा करें"),
    "choose_photo": ("Choose a photo first.", "முதலில் ஒரு புகைப்படத்தைத் தேர்ந்தெடுக்கவும்.", "पहले एक फ़ोटो चुनें।"),
    "checking_new": ("Checking the new photo with AI…", "AI புதிய புகைப்படத்தைச் சரிபார்க்கிறது…", "AI नई फ़ोटो की जांच कर रहा है…"),
    "resubmitting": ("Resubmitting…", "மீண்டும் சமர்ப்பிக்கிறது…", "दोबारा जमा हो रही है…"),
    "also_rejected": ("This photo was also rejected.", "இந்தப் புகைப்படமும் நிராகரிக்கப்பட்டது.", "यह फ़ोटो भी अस्वीकार कर दी गई।"),

    # ---- values shown to citizens
    "prio.High": ("High", "அதிகம்", "उच्च"), "prio.Medium": ("Medium", "நடுத்தரம்", "मध्यम"), "prio.Low": ("Low", "குறைவு", "निम्न"),
    "action.High": ("Immediate action", "உடனடி நடவடிக்கை", "तुरंत कार्रवाई"),
    "action.Medium": ("Handled within days", "சில நாட்களுக்குள் சரிசெய்யப்படும்", "कुछ दिनों में निपटारा"),
    "action.Low": ("Scheduled queue", "திட்டமிட்ட வரிசை", "नियमित कतार"),
    "status.Submitted": ("Submitted", "சமர்ப்பிக்கப்பட்டது", "जमा हुई"),
    "status.Under Review": ("Under Review", "பரிசீலனையில்", "समीक्षा में"),
    "status.Assigned": ("Assigned", "ஒதுக்கப்பட்டது", "सौंपी गई"),
    "status.In Progress": ("In Progress", "பணி நடைபெறுகிறது", "काम जारी"),
    "status.Resolved": ("Resolved", "தீர்க்கப்பட்டது", "हल हो गई"),
    "status.Invalid": ("Invalid", "செல்லாதது", "अमान्य"),
    "cat.Electricity": ("Electricity", "மின்சாரம்", "बिजली"), "cat.Roads": ("Roads", "சாலைகள்", "सड़कें"),
    "cat.Water": ("Water", "குடிநீர்", "पानी"), "cat.Sanitation": ("Sanitation", "சுகாதாரம்", "स्वच्छता"), "cat.Others": ("Others", "மற்றவை", "अन्य"),
    "dept.Electricity Dept": ("Electricity Dept", "மின்சாரத் துறை", "बिजली विभाग"),
    "dept.Roads & Engineering": ("Roads & Engineering", "சாலைகள் மற்றும் பொறியியல் துறை", "सड़क एवं अभियांत्रिकी विभाग"),
    "dept.Water Supply": ("Water Supply", "குடிநீர் வழங்கல் துறை", "जल आपूर्ति विभाग"),
    "dept.Health & Sanitation": ("Health & Sanitation", "சுகாதாரம் மற்றும் துப்புரவுத் துறை", "स्वास्थ्य एवं स्वच्छता विभाग"),
    "dept.General Administration": ("General Administration", "பொது நிர்வாகம்", "सामान्य प्रशासन"),
    "zone.North": ("North", "வடக்கு", "उत्तर"), "zone.South": ("South", "தெற்கு", "दक्षिण"), "zone.East": ("East", "கிழக்கு", "पूर्व"),
    "zone.West": ("West", "மேற்கு", "पश्चिम"), "zone.Central": ("Central", "மத்திய", "मध्य"),
    "place.None": ("None", "எதுவும் இல்லை", "कुछ नहीं"), "place.School": ("School", "பள்ளி", "स्कूल"),
    "place.Hospital": ("Hospital", "மருத்துவமனை", "अस्पताल"), "place.Bus Stop": ("Bus Stop", "பேருந்து நிறுத்தம்", "बस स्टॉप"),
    "place.Market": ("Market", "சந்தை", "बाज़ार"),
    "lang.English": ("English", "ஆங்கிலம்", "अंग्रेज़ी"), "lang.Tamil": ("Tamil", "தமிழ்", "तमिल"),
    "lang.Tanglish": ("Tanglish", "தமிங்கிலம்", "टैंग्लिश"), "lang.Hindi": ("Hindi", "இந்தி", "हिंदी"),
    "lang.Hinglish": ("Hinglish", "ஹிங்கிலிஷ்", "हिंग्लिश"),
}

_COL = {code: i for i, code in enumerate(LANGS)}
_BY_ENGLISH = {v[0]: k for k, v in S.items()}   # lets us translate a message we only know in English


def pick(lang):
    return lang if lang in LANGS else "en"


def text(key, lang="en", **values):
    row = S.get(key)
    out = row[_COL[pick(lang)]] if row else key
    for k, v in values.items():
        out = out.replace("{" + k + "}", str(v))
    return out


def from_english(message, lang):
    """Translate a fixed English message (e.g. from speech_ai) if we know it; otherwise return it unchanged."""
    key = _BY_ENGLISH.get(message)
    return text(key, lang) if key else message


def table(lang):
    """All strings for one language, for the browser."""
    col = _COL[pick(lang)]
    return {k: v[col] for k, v in S.items()}
