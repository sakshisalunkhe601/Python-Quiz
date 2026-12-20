# 🏆 KBC – The Ultimate Quiz Challenge

<p align="center">
  <img src="quizz.png" alt="KBC Quiz Game Logo" width="700">
</p>

<p align="center">
  <strong>Think Fast. Answer Smart. Become a Crorepati!</strong>
</p>

<p align="center">
  An interactive quiz game built using Python and Streamlit, inspired by the popular Kaun Banega Crorepati format.
</p>

<p align="center">
  🚀 <a href="https://python-quiz-gxazckmdceyspvfor4zdw9.streamlit.app/">Play Live Demo</a>
</p>

---

## 📌 About the Project

**KBC – The Ultimate Quiz Challenge** is an interactive quiz application developed using **Python and Streamlit**.

The game challenges players with multiple-choice questions across four difficulty levels. Players must select the correct answers, progress through the prize ladder, and aim to win the grand prize of **₹1 Crore**.

The application provides an engaging game-show experience with a custom-designed interface, randomized questions, answer validation, score tracking, and level progression.

## ✨ Features

- 🎮 Interactive quiz game with a game-show-inspired interface.
- 🏆 Four difficulty levels: Easy, Moderate, Hard, and Block Buster.
- 🔀 Randomized questions using JSON question banks.
- 💰 Prize progression from ₹100 to ₹1 Crore.
- ✅ Answer validation and score tracking.
- 📊 Live game progress and prize ladder.
- 🎨 Custom dark-themed UI with purple and gold styling.
- 🔄 Restart game functionality.

## 🖥️ Application Preview

### Welcome Screen

<p align="center">
  <img src="Screenshot 2026-12-20 135057.png" alt="KBC Game Welcome Screen" width="100%">
</p>

### Quiz Screen

<p align="center">
  <img src="Screenshot 2026-12-20 135012.png" alt="KBC Game Quiz Screen" width="100%">
</p>

## 💰 Game Levels & Prize Structure

| Level | Difficulty | Prize Range |
|---|---|---:|
| 01 | Easy | ₹100 – ₹300 |
| 02 | Moderate | ₹400 – ₹600 |
| 03 | Hard | ₹700 – ₹900 |
| 04 | Block Buster | ₹1 Crore |

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming and game logic |
| Streamlit | Web application and UI |
| JSON | Question bank and data storage |
| HTML & CSS | Custom UI styling |
| Git & GitHub | Version control and project hosting |
| Streamlit Community Cloud | Application deployment |

## 📂 Project Structure

```text
KBC-Quiz-Game/
│
├── streamlit_app.py
│
├── easy.json
├── moderate.json
├── hard.json
├── blockbuster.json
│
├── requirements.txt
│
├── assets/
│   ├── kbc-logo.webp
│   ├── welcome-screen.webp
│   └── quiz-screen.webp
│
└── .streamlit/
    └── config.toml
```

## ⚙️ Run Locally

Follow these steps to run the project on your computer.

**1. Clone the repository**

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

**2. Navigate to the project folder**

```bash
cd KBC-Quiz-Game
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Run the Streamlit application**

```bash
streamlit run streamlit_app.py
```

The application will open in your browser.

## 🌐 Live Demo

<p align="center">
  🚀 <a href="https://python-quiz-gxazckmdceyspvfor4zdw9.streamlit.app/"><strong>Click Here to Play KBC – The Ultimate Quiz Challenge</strong></a>
</p>

## 📚 What I Learned

Through this project, I gained practical experience in:

- Developing interactive applications using Python and Streamlit.
- Managing application state using Streamlit session state.
- Working with JSON files for storing and retrieving questions.
- Implementing random question selection and answer validation.
- Designing custom interfaces using HTML and CSS.
- Managing projects using Git and GitHub.
- Deploying Python applications using Streamlit Community Cloud.

## 🔮 Future Improvements

- Add a timer for each question.
- Introduce lifelines such as 50:50 and Audience Poll.
- Add a leaderboard to track top players.
- Include more question categories.
- Improve mobile responsiveness.

---

<p align="center">
  <strong>⭐ If you like this project, consider giving it a star on GitHub!</strong>
</p>

<p align="center">
  Made with ❤️ using Python and Streamlit
</p>