
import kivy

kivy.require('2.1.0')

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.core.clipboard import Clipboard
from datetime import datetime
import os


class WorkingSaveApp(App):
    def __init__(self):
        super().__init__()
        self.saved_items = []
        self.current_mode = "view"  # "view" или "save"

    def build(self):
        # Главный layout
        self.main_layout = BoxLayout(orientation='vertical', padding=10, spacing=10)

        # Создаем интерфейс просмотра
        self.create_view_interface()

        return self.main_layout

    def create_view_interface(self):
        """Создает основной интерфейс просмотра"""
        self.main_layout.clear_widgets()
        self.current_mode = "view"

        # Заголовок
        title = Label(text='Рабочее Сохранение', size_hint_y=0.1, font_size='20sp')
        self.main_layout.add_widget(title)

        # Кнопки
        btn_layout = BoxLayout(size_hint_y=0.1, spacing=10)

        save_btn = Button(text='Новая запись')
        save_btn.bind(on_press=self.show_save_interface)

        paste_btn = Button(text='Вставить из буфера')
        paste_btn.bind(on_press=self.quick_save)

        btn_layout.add_widget(save_btn)
        btn_layout.add_widget(paste_btn)
        self.main_layout.add_widget(btn_layout)

        # Область с сохраненными записями
        self.content_area = ScrollView()
        self.items_layout = BoxLayout(orientation='vertical', size_hint_y=None, spacing=5)
        self.items_layout.bind(minimum_height=self.items_layout.setter('height'))
        self.content_area.add_widget(self.items_layout)
        self.main_layout.add_widget(self.content_area)

        # Загружаем сохраненные записи
        self.load_items()

    def show_save_interface(self, instance):
        """Показывает интерфейс сохранения"""
        self.main_layout.clear_widgets()
        self.current_mode = "save"

        # Заголовок
        title = Label(text='Новая запись', size_hint_y=0.1, font_size='20sp')
        self.main_layout.add_widget(title)

        # Поле для заголовка
        self.title_input = TextInput(
            hint_text='Заголовок (необязательно)',
            size_hint_y=0.1,
            multiline=False
        )
        self.main_layout.add_widget(self.title_input)

        # Поле для текста
        self.text_input = TextInput(
            hint_text='Введите текст здесь...',
            size_hint_y=0.6
        )
        self.main_layout.add_widget(self.text_input)

        # Кнопки
        btn_layout = BoxLayout(size_hint_y=0.1, spacing=10)

        save_btn = Button(text='Сохранить')
        save_btn.bind(on_press=self.save_item)

        cancel_btn = Button(text='Отмена')
        cancel_btn.bind(on_press=lambda x: self.create_view_interface())

        paste_btn = Button(text='Вставить')
        paste_btn.bind(on_press=self.paste_text)

        btn_layout.add_widget(save_btn)
        btn_layout.add_widget(paste_btn)
        btn_layout.add_widget(cancel_btn)

        self.main_layout.add_widget(btn_layout)

    def paste_text(self, instance):
        """Вставляет текст из буфера"""
        try:
            text = Clipboard.paste()
            if text:
                self.text_input.text = text
        except:
            pass

    def quick_save(self, instance):
        """Быстрое сохранение из буфера"""
        try:
            text = Clipboard.paste()
            if text and text.strip():
                timestamp = datetime.now().strftime("%H:%M")
                self.save_to_file(f"Быстрая запись {timestamp}", text)
                self.create_view_interface()
        except:
            pass

    def save_item(self, instance):
        """Сохраняет новую запись"""
        text = self.text_input.text.strip()
        if text:
            title = self.title_input.text.strip() or f"Запись {datetime.now().strftime('%H:%M')}"
            self.save_to_file(title, text)
            self.create_view_interface()

    def save_to_file(self, title, content):
        """Сохраняет в файл"""
        try:
            # Создаем папку для сохранений, если её нет
            if not os.path.exists('saves'):
                os.makedirs('saves')

            # Создаем имя файла
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"saves/save_{timestamp}.txt"

            # Сохраняем в файл
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(f"Заголовок: {title}\n")
                f.write(f"Дата: {datetime.now().strftime('%d.%m.%Y %H:%M')}\n")
                f.write("=" * 40 + "\n")
                f.write(content)

        except Exception as e:
            print(f"Ошибка сохранения: {e}")

    def load_items(self):
        """Загружает сохраненные записи"""
        self.items_layout.clear_widgets()

        try:
            # Проверяем exists ли папка
            if not os.path.exists('saves'):
                label = Label(
                    text='Нет сохраненных записей\n\nНажмите "Новая запись" чтобы начать',
                    size_hint_y=None,
                    height=150
                )
                self.items_layout.add_widget(label)
                return

            # Получаем все файлы сохранений
            save_files = []
            for file in os.listdir('saves'):
                if file.startswith('save_') and file.endswith('.txt'):
                    save_files.append(file)

            # Сортируем по дате (новые сначала)
            save_files.sort(reverse=True)

            if not save_files:
                label = Label(
                    text='Нет сохраненных записей',
                    size_hint_y=None,
                    height=100
                )
                self.items_layout.add_widget(label)
                return

            # Показываем записи
            for filename in save_files[:20]:  # Показываем последние 20 записей
                self.add_save_item(filename)

        except Exception as e:
            print(f"Ошибка загрузки: {e}")

    def add_save_item(self, filename):
        """Добавляет элемент сохранения в список"""
        try:
            filepath = os.path.join('saves', filename)

            # Читаем заголовок и первые строки для предпросмотра
            with open(filepath, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                title = lines[0].replace('Заголовок: ', '').strip() if len(lines) > 0 else "Без названия"
                preview = ""
                if len(lines) > 3:
                    # Берем текст после разделителя
                    content_start = 0
                    for i, line in enumerate(lines):
                        if '=' * 40 in line:
                            content_start = i + 1
                            break
                    if content_start < len(lines):
                        preview = ''.join(lines[content_start:content_start + 2]).strip()

            # Создаем контейнер для элемента
            item_layout = BoxLayout(
                orientation='horizontal',
                size_hint_y=None,
                height=80,
                spacing=5
            )

            # Текстовая часть
            text_layout = BoxLayout(orientation='vertical')

            title_label = Label(
                text=title,
                size_hint_y=0.5,
                text_size=(400, None),
                halign='left'
            )

            preview_label = Label(
                text=preview[:80] + ('...' if len(preview) > 80 else ''),
                size_hint_y=0.5,
                text_size=(400, None),
                halign='left'
            )

            text_layout.add_widget(title_label)
            text_layout.add_widget(preview_label)

            # Кнопки
            btn_layout = BoxLayout(orientation='vertical', size_hint_x=0.4, spacing=2)

            view_btn = Button(text='Читать', size_hint_y=0.5)
            delete_btn = Button(text='Удалить', size_hint_y=0.5)

            view_btn.bind(on_press=lambda x, f=filename: self.view_item(f))
            delete_btn.bind(on_press=lambda x, f=filename: self.delete_item(f))

            btn_layout.add_widget(view_btn)
            btn_layout.add_widget(delete_btn)

            item_layout.add_widget(text_layout)
            item_layout.add_widget(btn_layout)

            self.items_layout.add_widget(item_layout)

        except Exception as e:
            print(f"Ошибка добавления элемента: {e}")

    def view_item(self, filename):
        """Просмотр полного текста записи"""
        self.main_layout.clear_widgets()

        try:
            filepath = os.path.join('saves', filename)

            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()

            # Заголовок
            title = Label(text='Просмотр записи', size_hint_y=0.1, font_size='20sp')
            self.main_layout.add_widget(title)

            # Текст
            text_display = TextInput(
                text=content,
                readonly=False,
                size_hint_y=0.7
            )
            self.main_layout.add_widget(text_display)

            # Кнопки
            btn_layout = BoxLayout(size_hint_y=0.1, spacing=10)

            copy_btn = Button(text='Копировать')
            copy_btn.bind(on_press=lambda x: self.copy_to_clipboard(content))

            back_btn = Button(text='Назад')
            back_btn.bind(on_press=lambda x: self.create_view_interface())

            btn_layout.add_widget(copy_btn)
            btn_layout.add_widget(back_btn)

            self.main_layout.add_widget(btn_layout)

        except Exception as e:
            print(f"Ошибка просмотра: {e}")
            self.create_view_interface()

    def copy_to_clipboard(self, text):
        """Копирует текст в буфер обмена"""
        try:
            Clipboard.copy(text)
        except:
            pass

    def delete_item(self, filename):
        """Удаляет запись"""
        try:
            filepath = os.path.join('saves', filename)
            os.remove(filepath)
            self.load_items()
        except Exception as e:
            print(f"Ошибка удаления: {e}")


if __name__ == '__main__':
    WorkingSaveApp().run()