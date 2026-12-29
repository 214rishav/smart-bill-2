from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from fpdf import FPDF
from fpdf.enums import XPos, YPos
from datetime import datetime
from pathlib import Path
from decimal import Decimal, InvalidOperation

class SmartBill(App):
    def build(self):
        self.title = 'Smart Bill'
        root = BoxLayout(orientation='vertical', padding=16, spacing=8)
        root.add_widget(Label(text='SMART BILL DEMO', font_size=26))
        self.fields = {}
        for name in ['Company name', 'Customer name', 'Item name',
                     'Quantity', 'Price (Rs.)']:
            field = TextInput(hint_text=name, multiline=False)
            self.fields[name] = field
            root.add_widget(field)
        self.status = Label(text='Enter bill details', text_size=(None, None))
        for title, action in [('Calculate Total', self.calculate),
                              ('Save PDF', self.save_pdf)]:
            button = Button(text=title)
            button.bind(on_press=action)
            root.add_widget(button)
        root.add_widget(self.status)
        return root

    def calculate(self, *_):
        try:
            q = Decimal(self.fields['Quantity'].text)
            p = Decimal(self.fields['Price (Rs.)'].text)
            if not q.is_finite() or not p.is_finite() or q <= 0 or p < 0:
                raise ValueError()
            total = q * p
            self.status.text = f'Total: Rs. {total:.2f}'
            return total
        except (InvalidOperation, ValueError):
            self.status.text = 'Enter valid quantity and price'
            return None

    def save_pdf(self, *_):
        total = self.calculate()
        if total is None:
            return
        try:
            pdf = FPDF()
            pdf.add_page()
            pdf.set_font('Helvetica', size=14)
            for name, field in self.fields.items():
                pdf.cell(0, 10, f'{name}: {field.text}', new_x=XPos.LMARGIN, new_y=YPos.NEXT)
            pdf.cell(0, 10, f'Total: Rs. {total:.2f}', new_x=XPos.LMARGIN, new_y=YPos.NEXT)
            path = Path(self.user_data_dir) / datetime.now().strftime('Bill_%Y%m%d_%H%M%S.pdf')
            pdf.output(str(path))
            self.status.text = f'Saved: {path.name}'
        except Exception:
            self.status.text = 'PDF failed. Use English text.'

SmartBill().run()
