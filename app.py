from flask import Flask, render_template, request, redirect, url_for, jsonify, session
from firebase_update import creat, read, update, dele
import base64
from PIL import Image
import io

app = Flask(__name__)
app.secret_key = "secret_key"

singin_data = {"username": "jj2", "password": 123456}
sing_in_bool = True
token = "wDPdQ8YJVhsqWLfor35E7Ywwe13qSrgoRFZ3dZNt"
database_url = "https://test-shop-project-7aed1-default-rtdb.firebaseio.com/"

@app.route('/home', methods=['GET','POST'])
def home():
    items = read(database_url, token, '/items')
    if items == None:
        items = {}
    items_num = len(items)
    if sing_in_bool == True:
        return render_template('index.html', items_num=items_num, items = items, username=singin_data["username"])
    return render_template('index.html', items_num=items_num, items = items, username="not sing in")

@app.route('/new_item', methods=['GET','POST'])
def new_item():
    name = request.form.get('name')
    price = request.form.get('price')
    description = request.form.get('description')
    file = request.files.get('file')
    number = request.form.get('number')
    user = singin_data["username"]
    if file and price and description:
        items_arr = read(database_url, token, f'/users/{user}/items_arr')
        if items_arr == None:
            items_arr = {}
        elif isinstance(items_arr, list):
            items_arr = {str(i): i for i in items_arr}
        img = Image.open(file)
        img = img.convert('RGB')
        img.thumbnail((300, 300))
        img_byte_arr = io.BytesIO()
        img.save(img_byte_arr, format='JPEG', quality=70)
        encoded_file = base64.b64encode(img_byte_arr.getvalue()).decode('utf-8')
        files = read(database_url, token, '/')
        id = files["items_num"]["value"]
        items_arr[str(id)] = str(id)
        update(database_url, token, f'/users/{user}/items_arr', items_arr)
        creat(database_url, token, "/items", {id:{"number": number,"user": user,"name": name,"img": encoded_file,"price": price, "description": description}})
        creat(database_url, token, '/items_num', {"value": int(id) + 1})
    else:
        redirect(url_for('new_item'))
    items = read(database_url, token, '/items')
    if items == None:
        items = {}
    items_num = len(items)
    return redirect(url_for('home'))

@app.route('/sing_in', methods=['GET','POST'])
def sing_in():
    mes = request.args.get('mes')
    return render_template('sing_in.html', mas=mes)

@app.route('/sing_in_back', methods=['GET','POST'])
def sing_in_back():
    global sing_in_bool
    data_base = read(database_url, token, "/users")
    if data_base is None:
        data_base = {}
    username_input = request.form.get('username')
    password_input = request.form.get('password')
    for users, passwords in data_base.items():
        if users == username_input and passwords["password"] == password_input:
            singin_data.clear()
            singin_data['username'] = username_input
            singin_data['password'] = password_input
            sing_in_bool = True
            print("sing in successful")
            return redirect(url_for('sing_in', mes="sing in successful"))
        else:
            continue
    print("wrong username or password")
    return redirect(url_for('sing_in', mes="wrong username or password"))

@app.route('/creat_account', methods=['GET','POST'])
def creat_account():
    mes = request.args.get('mes')
    return render_template('creat_account.html', mas=mes)

@app.route('/update_account', methods=['GET','POST'])
def update_account():
    items = read(database_url, token, '/items')
    if items == None:
        items = {}
    items_num = len(items)
    des = request.form.get("aco_des")
    num = request.form.get("aco_num")
    user = singin_data["username"]
    creat(database_url, token, f'/users/{user}/', {"des":des})
    creat(database_url, token, f'/users/{user}/', {"num":num})
    return redirect(url_for('account'))

@app.route('/creat_account_back', methods=['GET','POST'])
def creat_account_back():
    global sing_in_bool
    data_base = read(database_url, token, "/users")
    if data_base is None:
        data_base = {}
    username_input = request.form.get('username_c')
    password_input = request.form.get('password_c')
    for users, passwords in data_base.items():
        if users == username_input:
            print("account already exists")
            return redirect(url_for('creat_account', mes="account already exists"))
        else:
            continue
    singin_data.clear()
    singin_data['username'] = username_input
    singin_data['password'] = password_input
    creat(database_url, token, "/users", {username_input:{"number": None,"des": None ,"password": password_input}})
    sing_in_bool = True
    print("account created successfully")
    return redirect(url_for('creat_account', mes="account created successfully"))

@app.route('/account', methods=['GET','POST'])
def account():
    if sing_in_bool:
        username = singin_data['username']
        data = read(database_url, token, f'/users/{username}')
        items = read(database_url, token, '/items')
        if items == None:
            items = {}
        items_num = len(items)
        des = ''
        num = 0
        items_arr = []
        try:des = data.get('des')
        except:pass
        try:num = data.get('num')
        except:pass
        try:items_arr = data.get('items_arr')
        except:pass
        return render_template('account.html', des=des, num=num, username=username, items=items, items_num=items_num, items_arr=items_arr)
    else:
        return redirect(url_for('sing_in'))

@app.route('/profile', methods=['POST'])
def profile_post():
    data = request.get_json(silent=True)
    if not data:
        return jsonify(error="no json"), 400
    session['profile_user'] = data['user']
    return jsonify(success=True)

@app.route('/profile', methods=['GET'])
def profile():
    user = session.get('profile_user')
    items = read(database_url, token, '/items')
    if items == None:
        items = {}
    num = ''
    des = ''
    data = read(database_url, token, '/users')
    for key, value in data.items():
        if key == user:
            try:
                num = data[key]["num"]
            except:pass
            try:
                des = data[key]["des"]
            except:pass
    items_arr = read(database_url, token, f'/users/{user}/items_arr')
    return render_template('profile.html', user=user, num=num, des=des, items=items, items_arr=items_arr)

@app.route('/rename', methods=['GET','POST'])
def rename():
    global singin_data
    items = read(database_url, token, '/items')
    if items == None:
        items = {}
    items_num = len(items)
    if request.method == 'GET':
        return redirect(url_for('account'))
    data = read(database_url, token, f'/users/{singin_data["username"]}')
    items_arr = {}
    try:items_arr = data['items_arr']
    except:pass
    des = ''
    num = ''
    try:
        num = data['num']
    except:pass
    try:
        des = data['des']
    except:pass
    new_name = request.form.get("user_I")
    old_name = singin_data['username']
    print("new name:  ", new_name)
    if data and new_name:
        creat(database_url, token, "/users", {new_name: data})
        dele(database_url, token, f"/users/{old_name}")
        singin_data['username'] = new_name
        for i in items_arr:
            print("items_arr:  ", items_arr)
            print("id:  ", i)
            update(database_url, token, f'/items/{int(i)}', {"user": new_name})
        return redirect(url_for('account'))
    return redirect(url_for('account'))

@app.route('/sing_out', methods=['GET','POST'])
def sing_out():
    global singin_data
    global sing_in_bool
    singin_data = {}
    sing_in_bool = False
    items = read(database_url, token, '/items')
    if items == None:
        items = {}
    items_num = len(items)
    return redirect(url_for('home'))

@app.route('/item_del', methods=['GET','POST'])
def item_del():
    req = request.get_json()
    id = req.get('id')
    user = singin_data["username"]
    user_data = read(database_url, token, f'/users/{user}/')
    items_arr = {}
    all_items = read(database_url, token, '/items')
    
    if all_items is None:
        all_items = {}
    
    try:
        items_arr = user_data['items_arr']
        if isinstance(items_arr, list):
            items_arr = {str(i): i for i in items_arr}
    except:
        pass
    
    if id and id in items_arr:
        dele(database_url, token, f'/users/{user}/items_arr/{id}')
        dele(database_url, token, f'/items/{id}')
        
        new_items = {}
        new_id = 0
        
        for old_id in sorted([int(k) for k in all_items.keys()]):
            old_id_str = str(old_id)
            if old_id_str == id:
                continue
            
            item_data = all_items[old_id_str]
            item_owner = item_data.get('user')
            
            new_items[str(new_id)] = item_data
            
            if item_owner:
                owner_data = read(database_url, token, f'/users/{item_owner}')
                if owner_data and 'items_arr' in owner_data:
                    owner_items = owner_data['items_arr']
                    if isinstance(owner_items, list):
                        owner_items = {str(i): i for i in owner_items}
                    
                    if old_id_str in owner_items:
                        del owner_items[old_id_str]
                        owner_items[str(new_id)] = str(new_id)
                        update(database_url, token, f'/users/{item_owner}/items_arr', owner_items)
            
            new_id += 1
        
        dele(database_url, token, '/items')
        if new_items:
            creat(database_url, token, '/items', new_items)
        creat(database_url, token, '/items_num', {"value": new_id})
    
    return jsonify(success=True)

if __name__ == '__main__':
    app.run(debug=True, port=5000)