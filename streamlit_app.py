import streamlit as st
import random
import time
import base64

# --- PARAMÈTRES ---
NOTES_FR = ["DO", "RE", "MI", "FA", "SOL", "LA", "SI"]
MAX_QUESTIONS = 10

# Dictionnaires de notes au format ABC Notation -> Nom français
NOTES_TREBLE = [
    ("G,", "SOL"), ("A,", "LA"), ("B,", "SI"), ("C", "DO"), 
    ("D", "RE"), ("E", "MI"), ("F", "FA"), ("G", "SOL"), 
    ("A", "LA"), ("B", "SI"), ("c", "DO"), ("d", "RE"), 
    ("e", "MI"), ("f", "FA"), ("g", "SOL"), ("a", "LA")
]

NOTES_BASS = [
    ("E,,", "MI"), ("F,,", "FA"), ("G,,", "SOL"), ("A,,", "LA"), 
    ("B,,", "SI"), ("C,", "DO"), ("D,", "RE"), ("E,", "MI"), 
    ("F,", "FA"), ("G,", "SOL"), ("A,", "LA"), ("B,", "SI"), ("C", "DO")
]

# --- FONCTIONS ---
def render_music(clef, note_abc):
    """Génère la partition via ABCjs intégré dans une iframe native Streamlit."""
    clef_abc = "treble" if clef == "Sol" else "bass"
    html_code = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ margin: 0; padding: 0; overflow: hidden; background-color: #ffffff; }}
            .container {{
                display: flex;
                justify-content: center;
                align-items: center;
                border-radius: 10px;
                padding: 20px;
                box-shadow: 0 2px 5px rgba(0,0,0,0.1);
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <div id="paper"></div>
        </div>
        <script src="https://cdnjs.cloudflare.com/ajax/libs/abcjs/6.2.2/abcjs-basic-min.js"></script>
        <script>
            // Configuration de la partition avec des marges augmentées pour les notes graves
            var abc = "X:1\\nM:none\\nK:C clef={clef_abc}\\nL:1/1\\n{note_abc}|";
            ABCJS.renderAbc("paper", abc, {{
                scale: 2.5,
                staffwidth: 250,
                paddingtop: 30,
                paddingbottom: 50  // Augmenté pour éviter de rogner les lignes supplémentaires
            }});
        </script>
    </body>
    </html>
    """
    
    # Encodage en base64 pour passer le code à la fonction native st.iframe
    b64_html = base64.b64encode(html_code.encode("utf-8")).decode("utf-8")
    
    # Correction : suppression de l'argument 'scrolling' qui n'est plus supporté
    st.iframe(f"data:text/html;base64,{b64_html}", height=280)

def init_game():
    """Initialise ou réinitialise la session de jeu."""
    st.session_state.game_active = True
    st.session_state.current_question = 1
    st.session_state.score = 0
    st.session_state.history = []
    next_note()

def next_note():
    """Prépare la note suivante et déclenche le chronomètre."""
    clef = random.choice(["Sol", "Fa"])
    if clef == "Sol":
        note_abc, note_name = random.choice(NOTES_TREBLE)
    else:
        note_abc, note_name = random.choice(NOTES_BASS)
        
    st.session_state.current_clef = clef
    st.session_state.current_note_abc = note_abc
    st.session_state.current_note_name = note_name
    st.session_state.start_time = time.time()
    st.session_state.feedback = None

def check_answer(user_choice):
    """Vérifie la réponse, calcule le score en fonction du temps et passe à la suite."""
    time_taken = time.time() - st.session_state.start_time
    correct = (user_choice == st.session_state.current_note_name)
    
    points = 0
    if correct:
        # Score max : 100. On perd 5 points par seconde écoulée. Minimum : 50 points si juste.
        points = max(50, 100 - int(time_taken * 5))
        st.session_state.score += points
        st.session_state.feedback = f"✅ Bravo ! (+{points} pts, temps : {time_taken:.1f}s)"
    else:
        st.session_state.feedback = f"❌ Dommage, la bonne réponse était **{st.session_state.current_note_name}**."

    # Historique pour le récapitulatif final
    st.session_state.history.append({
        "question": st.session_state.current_question,
        "clef": st.session_state.current_clef,
        "expected": st.session_state.current_note_name,
        "answered": user_choice,
        "time": time_taken,
        "points": points
    })

    # Logique de progression
    if st.session_state.current_question < MAX_QUESTIONS:
        st.session_state.current_question += 1
        next_note()
    else:
        st.session_state.game_active = False

# --- INTERFACE UTILISATEUR (UI) ---
st.set_page_config(page_title="Apprenti Solfège", page_icon="🎵", layout="centered")

st.title("🎵 Apprenti Solfège")

# Initialisation silencieuse de l'état
if 'game_active' not in st.session_state:
    st.session_state.game_active = False

# ÉCRAN D'ACCUEIL
if not st.session_state.game_active and 'current_question' not in st.session_state:
    st.markdown("""
    Bienvenue dans votre application d'apprentissage de la lecture de notes !
    
    **Le principe :**
    * Vous devez identifier **10 notes** aléatoires (Clé de Sol ou Clé de Fa).
    * Plus vous répondez **vite et juste**, plus votre score est élevé (Max: 1000 pts).
    """)
    if st.button("▶️ Commencer la série", type="primary", use_container_width=True):
        init_game()
        st.rerun()

# ÉCRAN DE JEU
elif st.session_state.game_active:
    # Barre de progression et score actuel
    progress_val = (st.session_state.current_question - 1) / MAX_QUESTIONS
    st.progress(progress_val, text=f"Question {st.session_state.current_question} / {MAX_QUESTIONS}  |  Score actuel : {st.session_state.score} pts")
    
    # Affichage du feedback de la question précédente (le cas échéant)
    if st.session_state.feedback:
        if "✅" in st.session_state.feedback:
            st.success(st.session_state.feedback)
        else:
            st.error(st.session_state.feedback)

    # Affichage de la partition
    st.markdown(f"### Clé de {st.session_state.current_clef}")
    render_music(st.session_state.current_clef, st.session_state.current_note_abc)

    # Boutons de réponse
    st.write("Quelle est cette note ?")
    cols = st.columns(7)
    for i, note in enumerate(NOTES_FR):
        if cols[i].button(note, use_container_width=True):
            check_answer(note)
            st.rerun()

# ÉCRAN DE FIN
else:
    st.balloons()
    st.header("Série terminée ! 🎉")
    st.subheader(f"Votre score final : {st.session_state.score} / 1000")
    
    st.markdown("---")
    st.write("### Récapitulatif de votre série")
    
    # Création d'un tableau récapitulatif
    for item in st.session_state.history:
        icon = "✅" if item["expected"] == item["answered"] else "❌"
        texte_reponse = f"Vous avez dit {item['answered']}" if item["expected"] != item["answered"] else ""
        
        st.markdown(f"**{icon} Question {item['question']}** : Clé de {item['clef']}, **{item['expected']}**")
        st.caption(f"Temps : {item['time']:.1f}s | Points : {item['points']} {f'| *{texte_reponse}*' if texte_reponse else ''}")

    st.markdown("---")
    if st.button("🔄 Rejouer une série", type="primary", use_container_width=True):
        init_game()
        st.rerun()
