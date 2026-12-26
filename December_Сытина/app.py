import tkinter as tk, pymysql
from tkinter import ttk, messagebox as msg
from datetime import date
from pathlib import Path
from PIL import Image, ImageTk
root = tk.Tk()
root.geometry("1160x740")
root.option_add("*Background", "white")
root.option_add("*Font", "Calibri 12")
green = "#D2F6E7"
images = Path(__file__).parent / "images"
def photo(file):
    path = images / (file or "picture.png")
    try:
        picture = Image.open(path)
    except OSError:
        picture = Image.open(images / "picture.png")
    picture.thumbnail((145, 95))
    return ImageTk.PhotoImage(picture)
logo = photo("Чудо Обувь.png")
root.iconphoto(True, ImageTk.PhotoImage(Image.open(images / "Чудо Обувь.ico")))
def query(sql, *args):
    with db.cursor() as cursor:
        cursor.execute(sql, args)
        return cursor.fetchall()
def error(kind, reason, trace):
    if db.open:
        db.rollback()
    msg.showerror("Ошибка", str(reason) if kind is ValueError else f"Проверьте MySQL и остатки товара. {reason}")
root.report_callback_exception = error
try:
    db = pymysql.connect(host="localhost", user="root", password="root", database="Сытина_26-12-26", autocommit=True)
except pymysql.Error as reason:
    raise SystemExit(msg.showerror("Чудо Обувь", f"Проверьте MySQL и настройки подключения. {reason}"))
def button(parent, text, action):
    tk.Button(parent, text=text, command=action, bg="#70B2AF").pack(side="left", padx=4)
def page(title, back=None):
    for widget in root.winfo_children():
        widget.destroy()
    root.title("Чудо Обувь | " + title)
    bar = tk.Frame(root, bg=green)
    bar.pack(fill="x")
    tk.Label(bar, image=logo, bg=green).pack(side="left")
    tk.Label(bar, text=fio, bg=green).pack(side="right")
    if back:
        button(bar, "Назад", back)
    canvas = tk.Canvas(root, bg="white")
    scroll = ttk.Scrollbar(root, command=canvas.yview)
    scroll.pack(side="right", fill="y")
    canvas.pack(fill="both", expand=True)
    canvas.configure(yscrollcommand=scroll.set)
    body = tk.Frame(canvas, bg="white")
    canvas.create_window(0, 0, window=body, anchor="nw")
    body.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    root.bind("<MouseWheel>", lambda e: canvas.yview_scroll(-int(e.delta/120), "units"))
    return bar, body
def start(login=None):
    global user, fio, role
    rows = query("SELECT id,fio,role_name FROM clients WHERE login=%s", login)
    if login is not None and not rows:
        raise ValueError("Логин не найден. Проверьте написание.")
    user, fio, role = rows[0] if rows else (None, "", "")
    cart.clear()
    catalog()
def catalog():
    bar, body = page("Каталог")
    if not user:
        entry = tk.StringVar()
        tk.Entry(bar, textvariable=entry).pack(side="left")
        button(bar, "Войти по логину", lambda: start(entry.get().strip()))
    else:
        button(bar, "Выйти", start)
        button(bar, "Корзина", basket)
        if role in ("Менеджер", "Администратор"):
            button(bar, "Заказы", orders)
    find, category, sort = (tk.StringVar() for i in range(3))
    def refresh(*args):
        for row in body.winfo_children():
            row.destroy()
        rows = query("SELECT * FROM catalog")
        for item in sorted(rows, key=lambda x: x[-1], reverse=sort.get()=="Цена ↓"):
            if category.get() in ("", "Все категории", item[1]) and find.get().lower() in (item[4]+" "+item[6]).lower():
                card(body, item)
    if user:
        tk.Entry(bar, textvariable=find, width=13).pack(side="left")
        categories = [r[0] for r in query("SELECT DISTINCT category FROM products")]
        for var, values in [(category, ["Все категории"]+categories), (sort, ["Цена ↑","Цена ↓"])]:
            var.set(values[0])
            ttk.Combobox(bar, textvariable=var, values=values, state="readonly", width=len(values[0])+2).pack(side="left")
        for var in (find, category, sort):
            var.trace_add("write", refresh)
    refresh()
def card(body, item):
    pid, category, sub, file, name, maker, description, composition, price, total, cost = item
    row = tk.Frame(body, bd=1, relief="solid", bg="#ff8080" if total<=3 else "white")
    row.pack(fill="x", padx=10, pady=4)
    row.photo = photo(file)
    text = f"{maker} | {name}\n{category}\nКоличество пар — {total}\nСостав — {composition}"
    for label in [tk.Label(row,image=row.photo,width=155), tk.Label(row,text=text,width=66,wraplength=570,justify="left"), tk.Label(row,text=f"{cost} ₽",width=14)]:
        label.configure(bg=row["bg"])
        label.pack(side="left", fill="y")
        label.bind("<Button-1>", lambda e: detail(pid))
def detail(pid):
    item = query("SELECT * FROM catalog WHERE id=%s", pid)[0]
    sizes = query("SELECT size,id,available FROM stock_items WHERE product_id=%s ORDER BY size", pid)
    bar, body = page("Модель", catalog)
    card(body, item)
    tk.Label(body, text=item[6], wraplength=900).pack()
    tk.Label(body, text="Размерный ряд — "+", ".join(str(s) for s,i,n in sizes)).pack()
    options = {f"{s} (осталось {n})": i for s,i,n in sizes if n}
    if user and options:
        size = ttk.Combobox(body, values=list(options), state="readonly")
        size.current(0)
        size.pack()
        amount = tk.Spinbox(body, from_=1, to=999)
        amount.pack()
        button(body, "Добавить в заказ", lambda: change(options[size.get()], amount.get(), True))
    else:
        tk.Label(body, text="Доступно — "+(", ".join(options) or "нет размеров")).pack()
def change(key, value, add=False):
    available = query("SELECT available FROM stock_items WHERE id=%s", key)[0][0]
    count = int(value) if value.isdecimal() and len(value)<10 else 0
    if not 1 <= count <= available-(cart.get(key,0) if add else 0):
        raise ValueError(f"Введите целое число от 1 до {available} с учётом уже выбранных пар.")
    cart[key] = count + (cart.get(key,0) if add else 0)
    basket()
def orders():
    bar, body = page("Заказы", catalog)
    button(bar, "Новый заказ", catalog)
    for oid, day, client in query("SELECT o.id,order_date,fio FROM orders o JOIN clients c ON c.id=o.user_id ORDER BY o.id DESC"):
        row = tk.Frame(body)
        row.pack(anchor="w", pady=4)
        button(row, f"№{oid}   {day}   {client}", lambda k=oid: basket(k))
        button(row, "Удалить заказ", lambda k=oid: save(k, None))
def basket(oid=None, removed=(), day=None, discard=None):
    cart.pop(discard, None)
    bar, body = page(f"Заказ №{oid}" if oid else "Корзина", orders if oid else catalog)
    source = " FROM stock_items s JOIN catalog p ON s.product_id=p.id"
    if oid:
        rows = query("SELECT s.id,name,maker,size,quantity,i.price"+source+" JOIN order_items i ON i.stock_id=s.id WHERE order_id=%s", oid)
        day = tk.StringVar(value=day or query("SELECT order_date FROM orders WHERE id=%s", oid)[0][0])
        if role=="Администратор":
            tk.Entry(bar, textvariable=day).pack(side="left")
            button(bar, "Сохранить", lambda: save(oid, removed, day.get()))
    else:
        rows = [query("SELECT s.id,name,maker,size,%s,cost"+source+" WHERE s.id=%s", cart[k], k)[0] for k in cart]
        button(bar, "Подтвердить", lambda: save(None, ()))
        button(bar, "Отказаться", cancel)
    total = 0
    for key,name,maker,size,count,cost in rows:
        if key in removed:
            continue
        total += cost*count
        row = tk.Frame(body)
        row.pack(anchor="w", pady=5)
        tk.Label(row, text=f"{maker} | {name} • размер {size} • {count} × {cost} ₽", wraplength=660).pack(side="left")
        if not oid:
            amount = tk.StringVar(value=count)
            tk.Entry(row, width=4, textvariable=amount).pack(side="left")
            button(row, "Изменить", lambda k=key,f=amount: change(k,f.get()))
            button(row, "Убрать", lambda k=key: basket(discard=k))
        elif role=="Администратор":
            button(row, "Убрать", lambda k=key: basket(oid, removed+(k,), day.get()))
    tk.Label(body, text=f"Итого — {total} ₽", bg=green).pack()
def cancel():
    if msg.askyesno("Отмена", "Очистить корзину?", icon="warning"):
        cart.clear()
        catalog()
def save(oid, removed, day=None):
    try:
        day = date.fromisoformat(day) if oid and removed is not None else None
    except ValueError:
        raise ValueError("Введите существующую дату ГГГГ-ММ-ДД.")
    if not msg.askyesno("Подтверждение", "Удалить заказ?" if removed is None else "Сохранить заказ?", icon="warning"):
        return
    db.begin()
    if oid:
        items = {r[0] for r in query("SELECT stock_id FROM order_items WHERE order_id=%s FOR UPDATE", oid)}
        if not items or (removed is not None and not items.difference(removed)):
            raise ValueError("Откройте список заново. В заказе нужна хотя бы одна позиция.")
        for key in items if removed is None else removed:
            query("DELETE FROM order_items WHERE order_id=%s AND stock_id=%s", oid,key)
        if removed is None:
            query("DELETE FROM orders WHERE id=%s", oid)
        else:
            query("UPDATE orders SET order_date=%s WHERE id=%s", day,oid)
    else:
        if not cart:
            raise ValueError("Добавьте товар в корзину.")
        query("INSERT INTO orders(order_date,user_id) VALUES(CURDATE(),%s)", user)
        for key,count in cart.items():
            cost = query("SELECT cost FROM catalog JOIN stock_items s ON s.product_id=catalog.id WHERE s.id=%s",key)[0][0]
            query("INSERT INTO order_items VALUES(LAST_INSERT_ID(),%s,%s,%s)",key,count,cost)
        cart.clear()
    db.commit()
    msg.showinfo("Чудо Обувь", "Заказ удалён" if removed is None else "Заказ сохранён")
    orders() if role in ("Менеджер","Администратор") else catalog()
cart = {}
start()
root.mainloop()
