import asyncio
import random
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, FSInputFile
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage

# ================= КОНФИГ =================
API_TOKEN = '8980939016:AAF7RNdKNbhS7j_YYKz0SPgDgmL2_OY_aXs'

# Путь к твоей рекламной картинке (положи её в ту же папку)
PATH_TO_IMAGE = "photo_2026-07-19_07-34-03.jpg"

# ================= ТВОИ ВОПРОСЫ (9 штук) =================
QUESTIONS = [
    {
        "question": "She _ a student.",
        "options": ["am", "is", "are", "be"],
        "correct": 1  # is
    },
    {
        "question": "What _ you usually do on weekends?",
        "options": ["does", "is", "do", "are"],
        "correct": 2  # do
    },
    {
        "question": "Yesterday, I _ to the park with my friends.",
        "options": ["go", "goes", "went", "going"],
        "correct": 2  # went
    },
    {
        "question": "I _ in London for five years, but now I live in Paris.",
        "options": ["have lived", "lived", "am living", "live"],
        "correct": 1  # lived
    },
    {
        "question": "You _ study harder if you want to pass the exam.",
        "options": ["must", "should", "could", "would"],
        "correct": 1  # should
    },
    {
        "question": "If I _ a million dollars, I _ travel the world.",
        "options": ["had / would", "have / will", "had / will", "have / would"],
        "correct": 0  # had / would
    },
    {
        "question": "Could you please _ the music? It's too loud.",
        "options": ["turn up", "turn on", "turn down", "turn out"],
        "correct": 2  # turn down
    },
    {
        "question": "The new museum _ to be opened next month.",
        "options": ["expects", "is expected", "has expected", "will expect"],
        "correct": 1  # is expected
    },
    {
        "question": "_ had I started working when the alarm went off.",
        "options": ["No sooner", "Rarely", "Not only", "Hardly"],
        "correct": 3  # Hardly
    }
]


# ================= СИСТЕМА УРОВНЕЙ (макс балл = 9) =================
def get_level(score):
    if score <= 2:
        return "🔴 Начальный (A1)"
    elif score <= 4:
        return "🟠 Элементарный (A2)"
    elif score <= 6:
        return "🟡 Средний (B1)"
    elif score <= 8:
        return "🟢 Выше среднего (B2)"
    else:
        return "⭐ Продвинутый (C1)"


# ================= СТЕЙТЫ =================
class TestStates(StatesGroup):
    answering = State()


# ================= ИНИЦИАЛИЗАЦИЯ =================
storage = MemoryStorage()
bot = Bot(token=API_TOKEN)
dp = Dispatcher(storage=storage)

# ================= КНОПКА СТАРТ =================
start_kb = ReplyKeyboardMarkup(
    keyboard=[[KeyboardButton(text="🚀 Начать тест")]],
    resize_keyboard=True
)


# ================= /start =================
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    welcome_text = (
        "👋 Привет! Это небольшой тест на знание английского языка.\n\n"
        "📝 Тест состоит из 9 вопросов. Отвечай честно, выбирая кнопки ниже.\n"
        "После теста ты получишь свой примерный уровень и бонус! 🎁"
    )
    await message.answer(welcome_text, reply_markup=start_kb)


# ================= ЗАПУСК ТЕСТА =================
@dp.message(F.text == "🚀 Начать тест")
async def start_test(message: types.Message, state: FSMContext):
    shuffled_questions = random.sample(QUESTIONS, len(QUESTIONS))
    await state.update_data(questions=shuffled_questions, current_q=0, score=0)
    await state.set_state(TestStates.answering)
    await send_question(message, state)


async def send_question(message: types.Message, state: FSMContext):
    data = await state.get_data()
    questions = data['questions']
    current_q = data['current_q']

    if current_q >= len(questions):
        await finish_test(message, state)
        return

    q_data = questions[current_q]
    q_text = f"❓ Вопрос {current_q + 1} из {len(questions)}:\n{q_data['question']}"

    buttons = [
        [KeyboardButton(text=f"A) {q_data['options'][0]}")],
        [KeyboardButton(text=f"Б) {q_data['options'][1]}")],
        [KeyboardButton(text=f"В) {q_data['options'][2]}")],
        [KeyboardButton(text=f"Г) {q_data['options'][3]}")]
    ]
    kb = ReplyKeyboardMarkup(keyboard=buttons, resize_keyboard=True)

    await message.answer(q_text, reply_markup=kb)


# ================= ОБРАБОТКА ОТВЕТОВ =================
@dp.message(TestStates.answering)
async def process_answer(message: types.Message, state: FSMContext):
    data = await state.get_data()
    questions = data['questions']
    current_q = data['current_q']
    score = data['score']

    user_answer = message.text[0]
    answer_map = {'A': 0, 'Б': 1, 'В': 2, 'Г': 3}
    user_index = answer_map.get(user_answer, -1)

    correct_index = questions[current_q]['correct']
    if user_index == correct_index:
        score += 1
        await message.answer("✅ Верно!")
    else:
        await message.answer("❌ Неверно.")

    await state.update_data(current_q=current_q + 1, score=score)
    await send_question(message, state)


# ================= ФИНИШ =================
async def finish_test(message: types.Message, state: FSMContext):
    data = await state.get_data()
    score = data['score']
    level = get_level(score)

    # Сообщение с результатом
    result_text = (
        f"🏁 Тест пройден!\n\n"
        f"✅ Правильных ответов: {score} из {len(QUESTIONS)}\n"
        f"📊 Ваш примерный уровень: {level}\n\n"
        f"✨ Отличная работа!"
    )
    await message.answer(result_text, reply_markup=types.ReplyKeyboardRemove())

    # РЕКЛАМА
    try:
        image = FSInputFile(PATH_TO_IMAGE)
        caption = (
            "🎁 <b>Вам доступен 1 личный бесплатный урок!</b>\n\n"
            "На уроке мы определим ваш полный уровень знаний и составим план, "
            "что именно нужно отработать для достижения цели.\n\n"
            "👉 Для записи напишите <u>@enteacherr</u>"
        )
        await message.answer_photo(photo=image, caption=caption, parse_mode="HTML")
    except FileNotFoundError:
        text_ad = (
            "🎁 <b>Вам доступен 1 личный бесплатный урок!</b>\n\n"
            "На уроке мы определим ваш полный уровень знаний и поймем, "
            "что именно нужно отработать.\n\n"
            "👉 Для записи напишите <u>@ТВОЙ_ЛОГИН</u>"
        )
        await message.answer(text_ad, parse_mode="HTML")

    await state.clear()


# ================= ЗАПУСК =================
async def main():
    print("🤖 Бот запущен...")
    await dp.start_polling(bot)


if __name__ == '__main__':
    asyncio.run(main())