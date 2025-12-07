from PyQt5.QtPrintSupport import QPrinter, QPrintDialog
from PyQt5.QtGui import QTextDocument
from config import APP_NAME, APP_SUBTITLE, PHONE, COLORS


class PrintService:
    def __init__(self):
        pass

    def print_invoice(self, order):
        """
        Prints an invoice for the given order object.
        order: Order object (SQLAlchemy model)
        """
        # Prepare Data
        oid = order.id
        client = order.client_name
        phone = order.phone
        date_str = (
            order.order_date.strftime("%Y-%m-%d %I:%M %p")
            .replace("PM", "م")
            .replace("AM", "ص")
        )
        total = int(order.total_price)
        paid = int(order.paid_amount)
        remain = int(order.remaining_amount)

        # HTML Template
        html = f"""
        <div style="text-align: center; font-family: Arial, sans-serif; direction: rtl;">
            <h1 style="margin: 0; color: {COLORS['primary']};">{APP_NAME}</h1>
            <p style="margin: 5px 0; font-size: 14px;">{APP_SUBTITLE}</p>
            <p style="margin: 5px 0; font-size: 12px;">Tel: {PHONE}</p>
            <hr style="border: 1px dashed #000;">
            
            <table style="width: 100%; font-size: 14px;">
                <tr><td style="text-align: right;">رقم الإيصال:</td><td style="text-align: left; font-weight: bold;">#{oid}</td></tr>
                <tr><td style="text-align: right;">التاريخ:</td><td style="text-align: left;">{date_str}</td></tr>
                <tr><td style="text-align: right;">العميل:</td><td style="text-align: left;">{client}</td></tr>
                <tr><td style="text-align: right;">تليفون:</td><td style="text-align: left;">{phone}</td></tr>
            </table>
            
            <hr style="border-top: 1px dashed #000;">
            
            <table style="width: 100%; border-collapse: collapse; font-size: 12px;">
                <tr style="background-color: #eee;">
                    <th style="padding: 5px; text-align: right;">الخدمة</th>
                    <th style="padding: 5px; text-align: center;">العدد</th>
                    <th style="padding: 5px; text-align: left;">السعر</th>
                </tr>
        """

        # Items
        for item in order.items:
            s_total = int(item.price * item.qty)
            html += f"""
                <tr>
                    <td style="padding: 5px; border-bottom: 1px solid #ddd;">{item.service_name}</td>
                    <td style="padding: 5px; border-bottom: 1px solid #ddd; text-align: center;">{item.qty}</td>
                    <td style="padding: 5px; border-bottom: 1px solid #ddd; text-align: left;">{s_total}</td>
                </tr>
            """

        html += f"""
            </table>
            
            <hr style="border-top: 1px dashed #000;">
            
            <table style="width: 100%; font-size: 14px; font-weight: bold;">
                <tr><td style="text-align: right;">الإجمالي:</td><td style="text-align: left;">{total} ج.م</td></tr>
                <tr><td style="text-align: right;">المدفوع:</td><td style="text-align: left;">{paid} ج.م</td></tr>
                <tr><td style="text-align: right;">الباقي:</td><td style="text-align: left;">{remain} ج.م</td></tr>
            </table>
            
            <hr style="border-top: 1px dashed #000;">
            <p style="text-align: center; font-size: 11px; margin-top: 10px;">
                شكراً لتعاملكم معنا!<br>
                نسعد بخدمتكم دائماً
            </p>
        </div>
        """

        self._execute_print(html)

    def _execute_print(self, html):
        document = QTextDocument()
        document.setHtml(html)

        printer = QPrinter(QPrinter.HighResolution)
        dialog = QPrintDialog(printer)
        if dialog.exec_() == QPrintDialog.Accepted:
            document.print_(printer)
