import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv()

db = mysql.connector.connect(
    host = "localhost",
    user = "root",
    password = os.getenv("DB_PASSWORD"),
    database = "store_db"
)
cursor = db.cursor()

print ("\nWelcome to our grocery store ☺️")

cursor.execute("""CREATE TABLE if not exists inventory (
pid int auto_increment primary key,
product char(50),
price int,
qnt int
)""")

# inventory = {
#     1:{"apple  🍎":{"price":20,           "qnt":100}},
#     2:{"banana  🍌":{"price": 25,         "qnt":60}},
#     3:{"milk  🥛":{"price": 25,           "qnt":50}},
#     4:{"choclate  🍫":{"price":20,        "qnt":100}},          
#     5:{"egg  🥚":{"price":20,             "qnt":40}}
# }

cart =[]

def home ():
    cursor.execute("""SELECT * FROM inventory""")
    available = cursor.fetchall()
    print ("\npress 1 to see the available items")
    print ("press 2 to open cart")
    print ("press 3 to exit the store")
    print ("press 4 to open order history")
    print ("press 5 to add items to inventory")
    choice = (input("\nPlease enter your choice:"))
    if choice.isdigit() and choice in ["1","2","3","4","5"]:
        choice = int(choice)
        if choice == 1:
            print ("-"* 30)
            for prod in available:
                print (prod)
            print ("-"* 30) 
            print("\nTo add an item to cart write the item no.")
            print("write 'order' to place order of selected products")
            print("write 'back' to get back to home page or exit to exit store")
            Store().selecting(home,choice)
        elif choice == 2:
            Store().selecting(home,choice)
        elif choice == 3:
            return
        elif choice == 4:
            history(choice)
        elif choice == 5:
            stock_refil()
        return choice
    else:
        print("\nwrong input")
        home()

def stock_refil():
    product_name = str(input("Name the product:"))
    product_price = int(input("Price of product:"))
    quantity = int(input("Tell the quantity:"))
    cursor.execute("""INSERT INTO inventory (product ,price, qnt) values (%s,%s,%s)""",
    (product_name,product_price,quantity))
    db.commit()
    cursor.execute("""SELECT * from inventory""")
    adding_conf = cursor.fetchall()
    print (adding_conf)
    print ("\n product added")
    refil_exit = str(input("Wanna add more products (y/n)"))
    if refil_exit in ["y","Y"]:
        stock_refil()
    elif refil_exit in ["n","N"]:
        home()
    else:
        print("wrong input")
        home()

def confirmation():
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS products(
    id INT AUTO_INCREMENT PRIMARY KEY,
    name char(50),
    amount_paid INT,
    quantity INT
    )""")
    for item in cart:
        cursor.execute("INSERT INTO products(name ,quantity, amount_paid) values(%s,%s,%s)", 
        (item["product"],item['quantity'],item["price"]*item["quantity"]))
        cursor.execute("""UPDATE inventory SET qnt = qnt - (%s) where pid = (%s)""",
        (item['quantity'],item["pid"]))
    db.commit()
    print ("\n!ORDER PLACED! 🥳")

class Payment():
    def bill (self,home,choice):
        while True :
            money = 0
            print("\nyour cart")
            for item in cart:
                money += item["quantity"]*item["price"]
                final_amount=item["price"]*item["quantity"]
                print("-"*30)
                print(f"product:{item['product']}")
                print(f"price:{item['price']}")
                print(f"quantity:{item['quantity']}")
                print(f"payable amount:{final_amount}")
                print("-"*30)
            tell = str (input("Confirm your booking (y/n):"))
            if tell == "y" or tell == "Y":
                Payment().payment_method(self.bill,home,choice)
                break
            elif tell == "n" or tell == "N":
                Store().selecting(home,choice)
                break
            else:
                print ("\nwrong input")
                continue

    def payment_method (self,bill,home,choice):
        while True :
            print ("1. Cash on deliver\n2. UPI \n3. Card \n4. back") 
            pay =(input("please enter your mode of payment or choice:"))
            if pay == ("Cash on delivery") or pay == ("cash on deliver") or pay == ("cod") :
                confirmation ()
                break
            elif pay == ("upi") or pay == ("Upi") or pay == ("UPI"):
                upi_id = input("please tell your upi id and complete the paymet request:")
                print("checking......")
                conf = input("press y on completing payment and n to change payment method:")
                if conf == "y":
                    confirmation ()
                    break
                elif conf == "no":
                    Payment().bill (home,choice)
                    continue
                else :
                    print ("\ninvalid input")
                    continue
            elif pay == ("card") or pay == ("Card"):
                card_num = int(input("please enter the card number"))
                card_cvv = int(input("pleasee enter the cvv number"))
                print ("checking......")
                ask = input("press y on completing payment and n to change payment method")
                if ask == "y" or ask == "Y":
                    confirmation ()
                    break
                if ask == "n" or ask == "N":
                    bill ()
                else :
                    print ("\ninvalid input")
                    bill()
            elif pay == ("back") or pay == ("Back"):
                Store().selecting(home,choice)
            elif pay.isdigit():
                transition= int(pay)
                if transition == 1:
                    confirmation ()
                    break
                elif transition == 2:
                    upi_id = input("please tell your upi id and complete the paymet request:")
                    print("checking......")
                    ask = input("press y on completing and n to change method:")
                    if ask == "y":
                        confirmation ()
                        break
                    elif ask == "n":
                        continue
                    else :
                        print ("\ninvalid input")
                        continue
                elif transition == 3:
                    card_num = int(input("please enter the card number"))
                    card_cvv = int(input("pleasee enter the cvv number"))
                    print ("checking......")
                    ask = input("press y on completing payment and n to change payment method")
                    if ask == "y":
                        confirmation ()
                        break
                    elif ask == "n":
                        continue
                    else :
                        print ("\ninvalid input")
                        continue
                elif transition == 4:
                    Store().selecting(home,choice)
                elif pay not in "1234":
                    print ("\nplease input the value from given options")
                    continue
            else: 
                print ("\nplease input the value from given options")
                continue

class Store ():
    def __init__ (self):
        self.cart = cart
    def selecting(self,home,choice):
        cursor.execute ("""SELECT pid FROM inventory""")
        item_avail = (id[0] for id in cursor.fetchall())      
        while True :
            if choice == 1:
                itm_no = (input("\nPlease choose your product's or choice:"))
                if itm_no.isdigit() and int(itm_no) in item_avail :
                    num = int(itm_no)
                    cursor.execute(f"""SELECT product FROM inventory where pid = {num}""")
                    product_name = cursor.fetchone()
                    cursor.execute(f"""SELECT price FROM inventory where pid = {num}""")
                    price = cursor.fetchone()
                    cursor.execute(f"""SELECT qnt FROM inventory where pid = {num}""")
                    quantity = cursor.fetchone()
                    asked_qnt = int (input ("Tell the quantity u want:"))
                    if quantity[0] >= asked_qnt:
                        if len(self.cart) != 0:
                            for item in self.cart:
                                if item["product"] == product_name[0]:
                                    item["quantity"] += asked_qnt
                                else:
                                    continue
                        else:
                            self.cart.append({"pid" : num,
                            "product" : product_name[0],
                            "quantity":asked_qnt,
                            "price":price[0]
                            })
                            print("item added to cart!")
                        self.product = product_name[0]
                        self.price   = price[0]
                        self.quantity=quantity[0]
                        continue
                    else :
                        print("\nnot enough stock")
                        continue
                elif itm_no == "order":
                        Payment().bill(home,choice)
                        return "price" ,"quantity","product"
                elif itm_no == "back":
                    return home()
                elif itm_no == "exit":
                    break
                else:
                    print("\nwrong input")
                    continue
            elif choice == 2:
                print (cart)
                home()
            elif choice == 3:
                return
            else:
                print("\nwrong input")
                home()
        
def rev ():
    while True :
        review = str(input("\nWhould u like to review us🤗 (y/n):"))
        if review in "yY":
            print ("\n1. loved it 🤩 \n2. like it ☺️ \n3. nutral 😐 \n4. it was not good 🙁 \n5. it was worst 😣") 
            reply = (input("\nTell ur your openion:"))
            reply = str(reply)
            if reply not in "12345":
                print ("\nwrong input")
                continue
            else:
                print("thank you for your review it's valuble to us 🙂")
                break
        elif review in "Nn" :
            break
        elif review not in "YyNn":
            print ("\nwrong input")
            continue

def history (choice):
    if choice == 4 :   
        cursor = db.cursor()
        try :
            (cursor.execute("""SELECT * from products"""))
            data = cursor.fetchall()
        except (mysql.connector.errors.ProgrammingError):
            print ("No data to show")
            home()
        print("\npress 1 to view order history")
        print("press 2 to delete the history")
        print("press 3 to get back to home page")
        customer_intent = int(input("\ntell your choice:"))
        if customer_intent == 1:
            print ("\nyour history of orders are:")
            for datas in data:
                print("-"*30)
                print(datas)
        elif customer_intent == 2:
            print ("\nyour history of orders were:")
            for datas in data:
                print("-"*30)
                print(datas)
            history_delition = str (input("Are u sure u wanna clear the history? (y/n)"))
            if history_delition in ["y","Y"]:
                cursor.execute("""DROP TABLES products""")
                print ("\nhistory cleared!!")
                home()
            else:
                history(choice)
        elif customer_intent == 3:
            home()    
        else :
            print("wrong input please choose valid option")
            history(choice)
        ask_customer = str(input("wanna exit store? (y/n)"))
        if ask_customer in ["y","Y"]:
            pass
        else:
            home()

home()
rev()
print("\nTHANKS FOR VISITING ")