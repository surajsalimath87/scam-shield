"""Every sentence a parent can hear or read, in English, Hindi, Kannada and Telugu.

These are fixed sentences chosen by code. The scammer's text and the AI's text
are never read out, so nobody can talk to a parent through this phone call.
"""
from .rules import DANGER, DOUBT, NOTHING

LANGUAGES = {"en": "English", "hi": "हिन्दी", "kn": "ಕನ್ನಡ", "te": "తెలుగు"}

# Most useful reason first: only the top two are spoken.
REASONS = {
    "spy_app": {
        "en": "It is not a card or a bill. It is an app that can spy on your phone, for example by reading your bank codes.",
        "hi": "यह कोई कार्ड या बिल नहीं है। यह एक ऐप है जो आपके फ़ोन की जासूसी कर सकता है, जैसे बैंक के ओटीपी पढ़ना।",
        "te": "ఇది కార్డు లేదా బిల్లు కాదు. ఇది మీ ఫోన్‌పై నిఘా పెట్టగల యాప్. ఉదాహరణకు, మీ బ్యాంక్ ఓటీపీలను చదవగలదు.",
        "kn": "ಇದು ಕಾರ್ಡ್ ಅಥವಾ ಬಿಲ್ ಅಲ್ಲ. ಇದು ನಿಮ್ಮ ಫೋನ್ ಮೇಲೆ ಕಣ್ಣಿಡಬಲ್ಲ ಆ್ಯಪ್. ಉದಾಹರಣೆಗೆ, ನಿಮ್ಮ ಬ್ಯಾಂಕ್ ಓಟಿಪಿಗಳನ್ನು ಓದಬಹುದು."},
    "app_file": {
        "en": "It is an app sent in a message. Real banks and offices do not send apps this way.",
        "hi": "यह मैसेज में भेजा गया एक ऐप है। असली बैंक और दफ़्तर इस तरह ऐप नहीं भेजते।",
        "te": "ఇది మెసేజ్‌లో పంపిన యాప్. నిజమైన బ్యాంకులు, కార్యాలయాలు ఇలా యాప్‌లు పంపవు.",
        "kn": "ಇದು ಮೆಸೇಜ್‌ನಲ್ಲಿ ಕಳುಹಿಸಿದ ಆ್ಯಪ್. ನಿಜವಾದ ಬ್ಯಾಂಕ್‌ಗಳು, ಕಚೇರಿಗಳು ಹೀಗೆ ಆ್ಯಪ್ ಕಳುಹಿಸುವುದಿಲ್ಲ."},
    "fake_arrest": {
        "en": "It talks about an arrest on a phone or video call. No police officer or judge in India arrests anyone that way.",
        "hi": "इसमें फ़ोन या वीडियो कॉल पर गिरफ़्तारी की बात है। भारत में कोई पुलिस या जज इस तरह गिरफ़्तार नहीं करता।",
        "te": "ఇందులో ఫోన్ లేదా వీడియో కాల్‌లో అరెస్ట్ గురించి ఉంది. భారతదేశంలో ఏ పోలీసు, ఏ జడ్జి ఇలా అరెస్ట్ చేయరు.",
        "kn": "ಇದರಲ್ಲಿ ಫೋನ್ ಅಥವಾ ವಿಡಿಯೋ ಕಾಲ್‌ನಲ್ಲಿ ಅರೆಸ್ಟ್ ಮಾಡುವ ಮಾತಿದೆ. ಭಾರತದಲ್ಲಿ ಯಾವ ಪೊಲೀಸರೂ, ಯಾವ ಜಡ್ಜ್ ಕೂಡ ಹೀಗೆ ಅರೆಸ್ಟ್ ಮಾಡುವುದಿಲ್ಲ."},
    "asks_secret": {
        "en": "It asks for your secret code. No real bank or office ever asks for an O T P or PIN.",
        "hi": "इसमें आपका गुप्त कोड माँगा गया है। असली बैंक कभी ओटीपी या पिन नहीं माँगता।",
        "te": "ఇది మీ రహస్య కోడ్ అడుగుతోంది. నిజమైన బ్యాంకు ఎప్పుడూ ఓటీపీ లేదా పిన్ అడగదు.",
        "kn": "ಇದು ನಿಮ್ಮ ಗುಪ್ತ ಕೋಡ್ ಕೇಳುತ್ತಿದೆ. ನಿಜವಾದ ಬ್ಯಾಂಕ್ ಎಂದಿಗೂ ಓಟಿಪಿ ಅಥವಾ ಪಿನ್ ಕೇಳುವುದಿಲ್ಲ."},
    "qr_takes_money": {
        "en": "It says you will receive money, but this code takes money out of your account. You never scan a code to receive money.",
        "hi": "इसमें लिखा है कि पैसे मिलेंगे, पर यह कोड आपके खाते से पैसे काटता है। पैसे पाने के लिए कभी कोड स्कैन नहीं करना पड़ता।",
        "te": "డబ్బు వస్తుందని ఇందులో ఉంది, కానీ ఈ కోడ్ మీ ఖాతా నుండి డబ్బు తీసుకుంటుంది. డబ్బు పొందడానికి ఎప్పుడూ కోడ్ స్కాన్ చేయనవసరం లేదు.",
        "kn": "ಹಣ ಬರುತ್ತದೆ ಎಂದು ಇದರಲ್ಲಿದೆ, ಆದರೆ ಈ ಕೋಡ್ ನಿಮ್ಮ ಖಾತೆಯಿಂದ ಹಣ ತೆಗೆಯುತ್ತದೆ. ಹಣ ಪಡೆಯಲು ಎಂದಿಗೂ ಕೋಡ್ ಸ್ಕ್ಯಾನ್ ಮಾಡಬೇಕಾಗಿಲ್ಲ."},
    "copycat_link": {
        "en": "The link pretends to be a well known name, but the address is not theirs.",
        "hi": "इसका लिंक एक जाने-माने नाम जैसा दिखता है, पर वह उनका असली पता नहीं है।",
        "te": "ఇందులోని లింక్ ఒక ప్రముఖ సంస్థ పేరులా కనిపిస్తుంది, కానీ అది వారి అసలు చిరునామా కాదు.",
        "kn": "ಇದರ ಲಿಂಕ್ ಹೆಸರಾಂತ ಸಂಸ್ಥೆಯದ್ದರಂತೆ ಕಾಣುತ್ತದೆ, ಆದರೆ ಅದು ಅವರ ನಿಜವಾದ ವಿಳಾಸ ಅಲ್ಲ."},
    "app_link": {
        "en": "The link puts an unknown app on your phone.",
        "hi": "इसका लिंक आपके फ़ोन में एक अनजान ऐप डाल देता है।",
        "te": "ఇందులోని లింక్ మీ ఫోన్‌లో తెలియని యాప్‌ను పెడుతుంది.",
        "kn": "ಇದರ ಲಿಂಕ್ ನಿಮ್ಮ ಫೋನ್‌ಗೆ ಗೊತ್ತಿಲ್ಲದ ಆ್ಯಪ್ ಹಾಕುತ್ತದೆ."},
    "disguised_link": {
        "en": "The link hides where it really goes.",
        "hi": "इसका लिंक छिपाता है कि वह असल में कहाँ जाता है।",
        "te": "ఇందులోని లింక్ అసలు ఎక్కడికి వెళ్తుందో దాచిపెడుతోంది.",
        "kn": "ಇದರ ಲಿಂಕ್ ನಿಜವಾಗಿ ಎಲ್ಲಿಗೆ ಹೋಗುತ್ತದೆ ಎಂಬುದನ್ನು ಮುಚ್ಚಿಡುತ್ತಿದೆ."},
    "remote_app": {
        "en": "It wants you to install an app that lets a stranger control your phone.",
        "hi": "इसमें ऐसा ऐप लगाने को कहा गया है जिससे कोई अनजान आदमी आपका फ़ोन चला सकता है।",
        "te": "తెలియని వ్యక్తి మీ ఫోన్‌ను నడపగలిగే యాప్‌ను పెట్టుకోమని ఇది అడుగుతోంది.",
        "kn": "ಗೊತ್ತಿಲ್ಲದವರು ನಿಮ್ಮ ಫೋನ್ ನಡೆಸಬಹುದಾದ ಆ್ಯಪ್ ಹಾಕಿಕೊಳ್ಳಲು ಇದು ಹೇಳುತ್ತಿದೆ."},
    "police_threat": {
        "en": "It tries to frighten you with police or court trouble.",
        "hi": "इसमें पुलिस या कोर्ट का डर दिखाया गया है।",
        "te": "ఇది పోలీసులు, కోర్టు పేరుతో మిమ్మల్ని భయపెట్టాలని చూస్తోంది.",
        "kn": "ಇದು ಪೊಲೀಸ್, ಕೋರ್ಟ್ ಹೆಸರಿನಲ್ಲಿ ನಿಮ್ಮನ್ನು ಹೆದರಿಸಲು ನೋಡುತ್ತಿದೆ."},
    "keep_secret": {
        "en": "It tells you not to tell your family. Honest people never ask that.",
        "hi": "इसमें परिवार को न बताने के लिए कहा गया है। ईमानदार लोग ऐसा कभी नहीं कहते।",
        "te": "కుటుంబానికి చెప్పవద్దని ఇది అంటోంది. నిజాయితీ గలవారు అలా ఎప్పుడూ అడగరు.",
        "kn": "ಮನೆಯವರಿಗೆ ಹೇಳಬೇಡಿ ಎಂದು ಇದು ಹೇಳುತ್ತಿದೆ. ಪ್ರಾಮಾಣಿಕರು ಎಂದಿಗೂ ಹಾಗೆ ಹೇಳುವುದಿಲ್ಲ."},
    "power_cut": {
        "en": "It says your electricity will be cut. This is a common trick to make you call or pay.",
        "hi": "इसमें बिजली कटने की बात है। फ़ोन करवाने या पैसे लेने की यह एक आम चाल है।",
        "te": "మీ కరెంట్ కట్ చేస్తామని ఇందులో ఉంది. ఫోన్ చేయించడానికి, డబ్బు కట్టించడానికి ఇది ఒక సాధారణ మోసం.",
        "kn": "ನಿಮ್ಮ ಕರೆಂಟ್ ಕಟ್ ಮಾಡುತ್ತೇವೆ ಎಂದು ಇದರಲ್ಲಿದೆ. ಫೋನ್ ಮಾಡಿಸಲು ಅಥವಾ ಹಣ ಪಡೆಯಲು ಇದು ಸಾಮಾನ್ಯ ಮೋಸ."},
    "prize": {
        "en": "It promises a prize or money you did not expect.",
        "hi": "इसमें अचानक इनाम या पैसे मिलने का लालच है।",
        "te": "మీరు ఊహించని బహుమతి లేదా డబ్బు ఇస్తామని ఇది ఆశ చూపుతోంది.",
        "kn": "ನೀವು ನಿರೀಕ್ಷಿಸದ ಬಹುಮಾನ ಅಥವಾ ಹಣದ ಆಸೆ ತೋರಿಸುತ್ತಿದೆ."},
    "fee_first": {
        "en": "It asks you to pay a fee first.",
        "hi": "इसमें पहले फ़ीस भरने को कहा गया है।",
        "te": "ముందుగా ఫీజు కట్టమని ఇది అడుగుతోంది.",
        "kn": "ಮೊದಲು ಶುಲ್ಕ ಕಟ್ಟಿ ಎಂದು ಇದು ಕೇಳುತ್ತಿದೆ."},
    "family_stranger": {
        "en": "Someone says they are family on a new number. Call the old number and check first.",
        "hi": "कोई नए नंबर से ख़ुद को घर का बता रहा है। पहले पुराने नंबर पर फ़ोन करके पूछिए।",
        "te": "ఎవరో కొత్త నంబర్ నుండి మీ ఇంటివారని చెబుతున్నారు. ముందు పాత నంబర్‌కు ఫోన్ చేసి కనుక్కోండి.",
        "kn": "ಯಾರೋ ಹೊಸ ನಂಬರ್‌ನಿಂದ ನಿಮ್ಮ ಮನೆಯವರು ಎಂದು ಹೇಳುತ್ತಿದ್ದಾರೆ. ಮೊದಲು ಹಳೆಯ ನಂಬರ್‌ಗೆ ಫೋನ್ ಮಾಡಿ ಕೇಳಿ."},
    "easy_job": {
        "en": "It promises easy money for little work.",
        "hi": "इसमें थोड़े से काम के बदले आसान कमाई का लालच है।",
        "te": "కొద్దిపాటి పనికి సులభంగా డబ్బు వస్తుందని ఇది ఆశ చూపుతోంది.",
        "kn": "ಸ್ವಲ್ಪ ಕೆಲಸಕ್ಕೆ ಸುಲಭವಾಗಿ ಹಣ ಸಿಗುತ್ತದೆ ಎಂದು ಆಸೆ ತೋರಿಸುತ್ತಿದೆ."},
    "pdf_script": {
        "en": "The file has a hidden program inside it. An ordinary letter does not need one.",
        "hi": "इस फ़ाइल के अंदर एक छिपा हुआ प्रोग्राम है। साधारण चिट्ठी में इसकी ज़रूरत नहीं होती।",
        "te": "ఈ ఫైల్ లోపల ఒక ప్రోగ్రామ్ దాగి ఉంది. మామూలు ఉత్తరానికి అది అవసరం లేదు.",
        "kn": "ಈ ಫೈಲ್ ಒಳಗೆ ಒಂದು ಪ್ರೋಗ್ರಾಂ ಅಡಗಿದೆ. ಸಾಮಾನ್ಯ ಪತ್ರಕ್ಕೆ ಅದು ಬೇಕಾಗಿಲ್ಲ."},
    "pay_request": {
        "en": "It asks you to send money by UPI.",
        "hi": "इसमें यूपीआई से पैसे भेजने को कहा गया है।",
        "te": "యూపీఐ ద్వారా డబ్బు పంపమని ఇది అడుగుతోంది.",
        "kn": "ಯುಪಿಐ ಮೂಲಕ ಹಣ ಕಳುಹಿಸಲು ಇದು ಕೇಳುತ್ತಿದೆ."},
    "account_threat": {
        "en": "It says your account or card will be blocked.",
        "hi": "इसमें खाता या कार्ड बंद होने की बात है।",
        "te": "మీ ఖాతా లేదా కార్డు బ్లాక్ అవుతుందని ఇందులో ఉంది.",
        "kn": "ನಿಮ್ಮ ಖಾತೆ ಅಥವಾ ಕಾರ್ಡ್ ಬ್ಲಾಕ್ ಆಗುತ್ತದೆ ಎಂದು ಇದರಲ್ಲಿದೆ."},
    "short_link": {
        "en": "The link is shortened, so you cannot see where it goes.",
        "hi": "इसका लिंक छोटा किया हुआ है, इसलिए पता नहीं चलता कि वह कहाँ जाता है।",
        "te": "ఇందులోని లింక్‌ను చిన్నదిగా చేశారు, కాబట్టి అది ఎక్కడికి వెళ్తుందో కనిపించదు.",
        "kn": "ಇದರ ಲಿಂಕ್ ಚಿಕ್ಕದು ಮಾಡಲಾಗಿದೆ, ಹಾಗಾಗಿ ಅದು ಎಲ್ಲಿಗೆ ಹೋಗುತ್ತದೆ ಎಂದು ಕಾಣುವುದಿಲ್ಲ."},
    "odd_link": {
        "en": "The link has an unusual address.",
        "hi": "इसके लिंक का पता अजीब है।",
        "te": "ఇందులోని లింక్ చిరునామా వింతగా ఉంది.",
        "kn": "ಇದರ ಲಿಂಕ್ ವಿಳಾಸ ವಿಚಿತ್ರವಾಗಿದೆ."},
    "rush": {
        "en": "It is hurrying you so that you do not stop and think.",
        "hi": "इसमें जल्दी मचाई जा रही है ताकि आप सोच न पाएँ।",
        "te": "మీరు ఆలోచించకుండా ఉండాలని ఇది తొందరపెడుతోంది.",
        "kn": "ನೀವು ಯೋಚಿಸಬಾರದು ಎಂದು ಇದು ಆತುರಪಡಿಸುತ್ತಿದೆ."},
}

SAY = {
    "hello": {
        "en": "Hello. This is Scam Shield, the automatic helper that {family} set up for you. You sent me something to check.",
        "hi": "नमस्ते। मैं स्कैम शील्ड हूँ, वह ऑटोमैटिक सहायक जिसे {family} ने आपके लिए लगाया है। आपने मुझे जाँचने के लिए कुछ भेजा था।",
        "te": "నమస్కారం. నేను స్కామ్ షీల్డ్‌ని, {family} మీ కోసం పెట్టిన ఆటోమేటిక్ సహాయకాన్ని. మీరు నాకు పరిశీలించమని ఒకటి పంపారు.",
        "kn": "ನಮಸ್ಕಾರ. ನಾನು ಸ್ಕ್ಯಾಮ್ ಶೀಲ್ಡ್. {family} ನಿಮಗಾಗಿ ಇಟ್ಟಿರುವ ಆಟೋಮ್ಯಾಟಿಕ್ ಸಹಾಯಕ. ನೀವು ನನಗೆ ಪರಿಶೀಲಿಸಲು ಒಂದು ಕಳುಹಿಸಿದ್ದೀರಿ."},
    DANGER: {
        "en": "Please be careful. This looks like a scam.",
        "hi": "कृपया सावधान रहिए। यह धोखा लगता है।",
        "te": "దయచేసి జాగ్రత్త. ఇది మోసంలా కనిపిస్తోంది.",
        "kn": "ದಯವಿಟ್ಟು ಜಾಗ್ರತೆ. ಇದು ಮೋಸದಂತೆ ಕಾಣುತ್ತಿದೆ."},
    DOUBT: {
        "en": "I am not sure about this one. Please do nothing with it until you speak to {family}.",
        "hi": "मुझे इस पर पूरा भरोसा नहीं है। {family} से बात होने तक इसमें कुछ मत कीजिए।",
        "te": "దీని గురించి నాకు ఖచ్చితంగా తెలియదు. {family}తో మాట్లాడే వరకు దీనితో ఏమీ చేయకండి.",
        "kn": "ಇದರ ಬಗ್ಗೆ ನನಗೆ ಖಚಿತವಿಲ್ಲ. {family} ಜೊತೆ ಮಾತನಾಡುವವರೆಗೆ ಇದರೊಂದಿಗೆ ಏನೂ ಮಾಡಬೇಡಿ."},
    NOTHING: {
        "en": "I did not find a warning sign, but I can miss things. If it asks for money or a code, please ask {family} first.",
        "hi": "मुझे ख़तरे का कोई निशान नहीं मिला, पर मुझसे चूक हो सकती है। अगर इसमें पैसे या कोड माँगा जाए, तो पहले {family} से पूछिए।",
        "te": "నాకు ప్రమాద సూచన ఏదీ కనిపించలేదు, కానీ నేను పొరపాటు పడవచ్చు. ఇది డబ్బు లేదా కోడ్ అడిగితే, ముందు {family}ని అడగండి.",
        "kn": "ನನಗೆ ಅಪಾಯದ ಸೂಚನೆ ಕಾಣಲಿಲ್ಲ, ಆದರೆ ನನ್ನಿಂದ ತಪ್ಪಾಗಬಹುದು. ಇದು ಹಣ ಅಥವಾ ಕೋಡ್ ಕೇಳಿದರೆ, ಮೊದಲು {family} ಅವರನ್ನು ಕೇಳಿ."},
    "unread": {
        "en": "I could not open what you sent. Please do not tap on it until you speak to {family}.",
        "hi": "आपने जो भेजा, वह मुझसे खुल नहीं पाया। {family} से बात होने तक उसे मत दबाइए।",
        "te": "మీరు పంపినది నేను తెరవలేకపోయాను. {family}తో మాట్లాడే వరకు దాన్ని నొక్కకండి.",
        "kn": "ನೀವು ಕಳುಹಿಸಿದ್ದನ್ನು ನನಗೆ ತೆರೆಯಲು ಆಗಲಿಲ್ಲ. {family} ಜೊತೆ ಮಾತನಾಡುವವರೆಗೆ ಅದನ್ನು ಒತ್ತಬೇಡಿ."},
    "do_not": {
        "en": "Do not tap it, do not reply, and do not pay.",
        "hi": "इसे मत दबाइए, जवाब मत दीजिए, और पैसे मत भेजिए।",
        "te": "దాన్ని నొక్కకండి, జవాబు ఇవ్వకండి, డబ్బు పంపకండి.",
        "kn": "ಅದನ್ನು ಒತ್ತಬೇಡಿ, ಉತ್ತರ ಕೊಡಬೇಡಿ, ಹಣ ಕಳುಹಿಸಬೇಡಿ."},
    "question": {
        "en": "Did you already open it, pay money, or give anyone a code? Press 1 for yes. Press 2 for no.",
        "hi": "क्या आपने इसे खोल लिया है, पैसे भेजे हैं, या किसी को कोड बताया है? हाँ के लिए 1 दबाइए। नहीं के लिए 2 दबाइए।",
        "te": "మీరు ఇప్పటికే దాన్ని తెరిచారా, డబ్బు పంపారా, లేదా ఎవరికైనా కోడ్ చెప్పారా? అవును అయితే 1 నొక్కండి. కాదు అయితే 2 నొక్కండి.",
        "kn": "ನೀವು ಈಗಾಗಲೇ ಅದನ್ನು ತೆರೆದಿದ್ದೀರಾ, ಹಣ ಕಳುಹಿಸಿದ್ದೀರಾ, ಅಥವಾ ಯಾರಿಗಾದರೂ ಕೋಡ್ ಹೇಳಿದ್ದೀರಾ? ಹೌದು ಎಂದರೆ 1 ಒತ್ತಿ. ಇಲ್ಲ ಎಂದರೆ 2 ಒತ್ತಿ."},
    "yes": {
        "en": "Thank you for telling me. This is not your fault. Turn off your phone's internet now, and call the cyber crime helpline, 1 9 3 0. I am calling {family} right away.",
        "hi": "बताने के लिए धन्यवाद। इसमें आपकी कोई ग़लती नहीं है। अभी फ़ोन का इंटरनेट बंद कीजिए और साइबर हेल्पलाइन 1 9 3 0 पर फ़ोन कीजिए। मैं अभी {family} को फ़ोन कर रहा हूँ।",
        "te": "చెప్పినందుకు ధన్యవాదాలు. ఇందులో మీ తప్పు లేదు. ఇప్పుడే ఫోన్ ఇంటర్నెట్ ఆపేసి, సైబర్ హెల్ప్‌లైన్ 1 9 3 0 కి ఫోన్ చేయండి. నేను వెంటనే {family}కి ఫోన్ చేస్తున్నాను.",
        "kn": "ಹೇಳಿದ್ದಕ್ಕೆ ಧನ್ಯವಾದ. ಇದರಲ್ಲಿ ನಿಮ್ಮ ತಪ್ಪಿಲ್ಲ. ಈಗಲೇ ಫೋನ್ ಇಂಟರ್ನೆಟ್ ಆಫ್ ಮಾಡಿ, ಸೈಬರ್ ಸಹಾಯವಾಣಿ 1 9 3 0 ಗೆ ಫೋನ್ ಮಾಡಿ. ನಾನು ಈಗಲೇ {family} ಅವರಿಗೆ ಫೋನ್ ಮಾಡುತ್ತಿದ್ದೇನೆ."},
    "no": {
        "en": "Very good. You did the right thing by asking first. You can delete it now. I will let {family} know.",
        "hi": "बहुत अच्छा। पहले पूछकर आपने सही किया। अब आप इसे मिटा सकते हैं। मैं {family} को बता दूँगा।",
        "te": "చాలా మంచిది. ముందు అడిగి మీరు సరైన పని చేశారు. ఇప్పుడు దాన్ని తొలగించవచ్చు. నేను {family}కి తెలియజేస్తాను.",
        "kn": "ತುಂಬಾ ಒಳ್ಳೆಯದು. ಮೊದಲು ಕೇಳಿ ನೀವು ಸರಿಯಾದ ಕೆಲಸ ಮಾಡಿದ್ದೀರಿ. ಈಗ ಅದನ್ನು ಅಳಿಸಬಹುದು. ನಾನು {family} ಅವರಿಗೆ ತಿಳಿಸುತ್ತೇನೆ."},
    "none": {
        "en": "I did not hear an answer. I will ask {family} to call you.",
        "hi": "मुझे जवाब नहीं मिला। मैं {family} से कहूँगा कि आपको फ़ोन करें।",
        "te": "నాకు జవాబు వినిపించలేదు. మీకు ఫోన్ చేయమని {family}కి చెబుతాను.",
        "kn": "ನನಗೆ ಉತ್ತರ ಕೇಳಿಸಲಿಲ್ಲ. ನಿಮಗೆ ಫೋನ್ ಮಾಡಲು {family} ಅವರಿಗೆ ಹೇಳುತ್ತೇನೆ."},
    "family_urgent": {
        "en": "This is Scam Shield, an automatic call. {parent} received a scam and has already opened it, paid, or shared a code. Please call {parent} now, and call 1 9 3 0 together.",
        "hi": "यह स्कैम शील्ड की ऑटोमैटिक कॉल है। {parent} के पास एक धोखे वाला मैसेज आया है, और वे उसे खोल चुके हैं, पैसे भेज चुके हैं, या कोड बता चुके हैं। कृपया {parent} को अभी फ़ोन कीजिए और साथ मिलकर 1 9 3 0 पर फ़ोन कीजिए।",
        "te": "ఇది స్కామ్ షీల్డ్ ఆటోమేటిక్ కాల్. {parent}కి ఒక మోసపు మెసేజ్ వచ్చింది, వారు ఇప్పటికే దాన్ని తెరిచారు, డబ్బు పంపారు, లేదా కోడ్ చెప్పారు. దయచేసి ఇప్పుడే {parent}కి ఫోన్ చేసి, కలిసి 1 9 3 0 కి ఫోన్ చేయండి.",
        "kn": "ಇದು ಸ್ಕ್ಯಾಮ್ ಶೀಲ್ಡ್‌ನ ಆಟೋಮ್ಯಾಟಿಕ್ ಕಾಲ್. {parent} ಅವರಿಗೆ ಒಂದು ಮೋಸದ ಮೆಸೇಜ್ ಬಂದಿದೆ. ಅವರು ಈಗಾಗಲೇ ಅದನ್ನು ತೆರೆದಿದ್ದಾರೆ, ಹಣ ಕಳುಹಿಸಿದ್ದಾರೆ, ಅಥವಾ ಕೋಡ್ ಹೇಳಿದ್ದಾರೆ. ದಯವಿಟ್ಟು ಈಗಲೇ {parent} ಅವರಿಗೆ ಫೋನ್ ಮಾಡಿ, ಇಬ್ಬರೂ ಸೇರಿ 1 9 3 0 ಗೆ ಫೋನ್ ಮಾಡಿ."},
}


def top_reasons(signs, lang, most=2):
    order = {sign: n for n, sign in enumerate(REASONS)}
    ranked = sorted((s for s in signs if s in REASONS), key=lambda s: (-signs[s]["weight"], order[s]))
    return [REASONS[s][lang] for s in ranked[:most]]


def parent_call(verdict, signs, lang, names, unread=False):
    """The full script of one call: lines, one question, and a line per answer."""
    def say(key):
        return SAY[key][lang].format(**names)

    if unread:
        return {"lang": lang, "lines": [say("hello"), say("unread")], "question": None, "answers": {}}
    lines = [say("hello"), say(verdict)]
    if verdict == NOTHING:
        return {"lang": lang, "lines": lines, "question": None, "answers": {}}
    lines += top_reasons(signs, lang)
    if verdict == DANGER:
        lines.append(say("do_not"))
    return {"lang": lang, "lines": lines, "question": say("question"),
            "answers": {"yes": say("yes"), "no": say("no"), "none": say("none")}}


def family_call(lang, names):
    return {"lang": lang, "lines": [SAY["family_urgent"][lang].format(**names)],
            "question": None, "answers": {}}
