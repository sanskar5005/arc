import voice.speech_output as m

s = m.SpeechOutput()

print("1) Madhur + Devanagari")
m.ONLINE_VOICE = "hi-IN-MadhurNeural"
s.speak("यस सर। मैं ए आर सी हूँ, आपका पर्सनल असिस्टेंट। बताइए, आज मैं आपकी क्या मदद करूँ?")

print("2) Prabhat + Roman Hinglish")
m.ONLINE_VOICE = "en-IN-PrabhatNeural"
s.speak("Yes, sir. Main A R C hoon, aapka personal assistant. Bataiye, aaj main aapki kya madad karun?")
