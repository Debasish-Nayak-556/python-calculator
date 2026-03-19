# python-calculator
🧮 A sleek dark-themed Python calculator with Standard, Scientific &amp; History modes — built with Tkinter. Supports trig, logarithms, factorials, memory, keyboard input and more.
# ⬡ CALC · ULTRA — Python Calculator

A feature-rich, visually stunning calculator built with Python and Tkinter.

---

## 🚀 Features

### Standard Mode
- Basic arithmetic: + − × ÷
- Percentage (%)
- Sign toggle (±)
- Backspace & Clear

### Scientific Mode
- **Trigonometry**: sin, cos, tan, asin, acos, atan
- **Angle units**: DEG / RAD / GRAD toggle
- **Powers & Roots**: x², x³, xʸ, √, ∛
- **Logarithms**: log₁₀, ln, log₂
- **Exponential**: 10ˣ, eˣ
- **Special**: n! (factorial), |x| (absolute value), 1/x
- **Constants**: π (pi), e (Euler's number)
- **Scientific notation**: EE (×10ⁿ)
- **Memory**: MC, MR, M+, M−, MS

### History Mode
- Scrollable history of all calculations
- Double-click any entry to reuse the result

### Keyboard Support
| Key | Action |
|-----|--------|
| 0–9, .  | Input digits |
| + − * / | Operators |
| Enter / Return | Calculate |
| Backspace | Delete last char |
| Esc / Delete | Clear |
| ^ | Power (x^y) |
| % | Modulo |

---

## 🛠️ Requirements

- Python 3.7+
- Tkinter (included with standard Python installation)

---

## ▶️ How to Run

```bash
python calculator.py
```

---

## 📁 File Structure

```
calculator_project/
├── calculator.py     ← Main application
└── README.md         ← This file
```

---

## 🎨 Design

Dark-themed UI with:
- Cyan (`#00e5ff`) accent for operators and results
- Purple (`#7c3aed`) accent for scientific functions
- Gold (`#ffd700`) for constants and factorial
- Red (`#ff6b6b`) for clear/backspace
- Monospace Courier New font throughout

---

## ℹ️ Notes

- Implicit multiplication is supported: `2(3+4)` evaluates correctly
- Complex results are displayed in `a+bj` notation
- Memory is preserved across calculations within a session
