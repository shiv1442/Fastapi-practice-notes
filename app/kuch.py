# #File Upload and Static Files
# #Upload files, Serve image/files, interview questions

# from fastapi import FastAPI, UploadFile, File, HTTPException
# from fastapi.staticfiles import StaticFiles
# import os
# import shutil

# app = FasAPI() 

# #step 1 : Ensure uploads folder exists

# UPLOAD_DIR = "uploads"
# if not os.path.exists(UPLOAD_DIR):
#     os.makedirs(UPLOAD_DIR)

# #STEP 2: static file setup
# #URL:HTTP://127.0.0.<port>/FILES/<Filename>
# #creating public file path that we can give to ui as well 
# app.mount("/files", StaticFiles(directory= UPLOAD_DIR), name = "files")

# #STEP 3: Upload file api
# @app.post("/upload")
# def upload_file(file:UploadFile=File(...)):
#     filename = file.filename
#     file_path = os.path.join(UPLOAD_DIR,filename)

#     if not filename:
#         raise HTTPException(status-code=400, detail="File not selected")
#         with open(file_path,"wb") as buffer
#         shutil.copyfileobj(file.file, buffer)

#         return{
#             "message":"File Uploaded successfully",
#             "fileName":filesname,
#             "file_url": f"http://127.0.0.1:8000/files/{filename}"

#         }

# #Step 4: Get File URL API

# @app.get("files/{filename}")
# def get_file(filename:str):

#     file_path = os.path.join(UPLOAD_DIR)

#     iF not os.path.exists(file_path):
#         raise HTTPException(status_code=404, detail="File not found")
#     return StaticFiles(directory=UPLOAD_DIR).serve_file(filename)

# #how to upload file, what is statiscfiles, 


# #OAuth2 + JWT ( real prod level)
# #Secure routes, Token validation, Password hashing, Interview questions
# #install OAuth2, jwt, multipart using-
# # pip install "python-jose" "passlib[bcrypt]" "python-multipart"


# from fastapi import FastAPI, Depends, HTTPException
# from jose import jwt
# from datetime import datetime, timedelta, timezone
# from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
# from passlib.context import CryptContext

# app = FastAPI()

# #JWT CONFIG
# SECRET_KEY= "mysecret"
# #encryption type algorighm that uses secret key for small applicaiton, there is  one algo HS152 which has sceret key and strong hasing and one is RS256 public and private key dono rkhti h , produciton me use hoti h, one ES256 high secure, we are using basinc
# ALGORITHM= "HS256"
# ACCESS_TOKEN_EXPIRY_MINUTES=30

# #Password Hashing Setup
# pwd_context = CryptContext(schemes=["bcrypt"])


# #OauthSetu
# oauth2_schema = OAuth2PasswordBearer(tokenUrl="login")

# #Dummy user DB
# fake_user_db = {
#     "admin":{
#         "username":"admin",
#         "hashed_password":pwd_context.hash("1234")
#     }
# }

# #Hash password
# def hash_password(password:str):
#     return pwd_context.hash(password)

# #verify_password
# def verify_password(plain_password, hashed_password):
#     return pwd_context.verify(plain_password,hashed_password)

# def create_token(data:dict):
#     to_encode = data.copy()
#     expire= datetime.now(timezone.utc) + timedelta(minutes=30)
#     to_encode.update({
#         "exp":expire
#     })
#     token= jwt.encode(to_encode,SECRET_KEY,algorithm=ALGORITHM)
#     return token

# #Login API(OAuth2 Form)
# @app.post("/login")
# def login(form_data:OAuth2PasswordRequestForm=Depends()):
#     user = fake_user_db.get(form_data.username)
#     if not user or not verify_password(form_data.password, user["hashed_password"]):
#         raise HTTPException(
#             status_code=400,
#             detail="Invalid username or password"
#         )
#     access_token = create_token({
#         "sub":user["username"]
#     })

#     return{
#         "access_token":access_token,
#         "token_type":"bearer"
#     }


# #verify token
# def verify_token(token:str = Depends(oauth2_schema)):
#     try:
#         payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
#         username:str=payload.get("sub")

#         if username is None:
#             raise HTTPException(
#                 status_code=401, 
#                 detail="Invalid token"
#             )
#         return username
#     except jwt.JWTError:
#         raise HTTPException(
#             status_code=401,
#             detail="Invalid token"
#         )

    
# #protected api that will work when user is valid
# @app.get("/protected")
# def protected_data(username:str= Depends(verify_token)):
#     return{
#         "message":"Access Granted",
#         "user":username
#     }


#interview - what is Oauth2 , why password hashing used.
# what isuse of jwt, how to check token validation
# what is Oauth2validationbearer








#Authentication Basics
#JWT intro, Token-based authentication, Login API, Interview questions
#Authorized/Unauthorized user

#Autheication means verifying user- login/sign up api or token verify.
#JWT- json web token this we get after user gets login, users information ,secret signature and user permission will be in that token
#jiske through user permission defined.

#User logins- back-end  validate creds and create token and that token will be used for every request
#token -  consist of 3 things- 1. header(tell which hashing technique being used)
#2. payload -  users infor- name , expire token, latitudue
#3.signature- which cryptograpghy
# authorized that user can use, otherwise 401
#pip install python-jose  (javascript object signature and encryption - that is standard that is used to securly sigup or encrypt json and used through jwt )


# from fastapi import FastAPI, Depends, HTTPException, Header
# from jose import jwt
# from datetime import datetime, timedelta, timezone

# app = FastAPI()

# SECRET_KEY= "mysecret"

# #encryption type algorighm that uses secret key for small applicaiton, there is  one algo HS152 which has sceret key and strong hasing and one is RS256 public and private key dono rkhti h , produciton me use hoti h, one ES256 high secure, we are using basinc
# ALGORITHM= "HS256"

# def create_token(data:dict):
#     to_encode = data.copy()
#     expire= datetime.now(timezone.utc) + timedelta(minutes=30)
#     to_encode.update({
#         "exp":expire
#     })
#     token= jwt.encode(to_encode,SECRET_KEY,algorithm=ALGORITHM)
#     return token

# #Login API(Token generate)
# @app.post("/login")
# def login(username:str,password:str):
#     if username!="admin" or password!="1234":
#         raise HTTPException(
#             status_code=401,
#             detail= "Invalid username and password"
#         )
#     token= create_token({
#         "sub":username
#     })
#     return{
#         "access_token":token
#     }

# #verify token

# def verify_token(token:str=Header(None)):
#     try:
#         payload = jwt.decode(token,SECRET_KEY, algorithms=[ALGORITHM])
#         return payload
#     except Exception as e:
#         raise HTTPException(status_code=401, detail=f"Invalid token: {e}")


# #protected api that will work when user is valid
# @app.get("/secure")
# def secure_data(user= Depends(verify_token)):
#     return{
#         "message":"Secure Data Accessed",
#         "user":user
#     }


    #interview question- autheitication kya hota h, jwt kya hota, token based authtication kese hotah,
    #jwt k kitne part hote h(header, payload, signature #token expire kyo honi chaye, 





"""
JWT authentication flow (from the sequence diagram)

Client                                   Server
| 1. Login (username & password / Google / Facebook)  -->
|                                  2. Validate credentials
|                                  3. Create & sign token
| <-- 4. Send token (Authorization: Bearer <token>)
| 5. Store token
| 6. GET /user/info  (Authorization: Bearer <token>)  -->
|                                  7. Validate token
| <-- 8. Send data   (or 401 Unauthorized)

Only the Python standard library is used. Run:  python jwt_auth_flow.py
"""




# #Async Programming
# #async/await
# #Why async matters
# #Performance benefits
# #Interview Questions

# #1 hi time pe multiple request, non blocking execution

# import time
# from fastapi import FastAPI
# import asyncio

# app = FastAPI()

# @app.get("/")
# async def home():
#     await asyncio.sleep(3)
#     return{
#         "messsage": "Async API"
    # }

    #interview- what is sync programing,what is async/await, async vs sync, why fastapi uses

# def task():
#     time.sleep(3)
#     return "done"

# async def task():
#     await asyncio.sleep(4)
#     return "Done"









# #Building CRUD API with Database(CREATE-INsert data)
# #WhaT IS CREATE? FLOW OF CREATE API, Testing with Swagger UI & DB, Interview questions


# from sqlalchemy import create_engine,Column,Integer, String,Text
# from sqlalchemy.orm import sessionmaker, declarative_base, Session
# from fastapi import FastAPI, Depends, HTTPException

# app = FastAPI()

# #about session maker, declarative_base and create_engine
# #db url path - syntax what is what
# DATABASE_URL = "sqlite:///./test.db"

# #create_engine is a method to cretae db connection, what it can take as paramter?
# engine = create_engine(
#     DATABASE_URL,
#     connect_args={"check_same_thread":False}
# )

# #returns session object to perform operations
# sessionLocal = sessionmaker(bind=engine)
# Base = declarative_base()

# #Model (Table)
# class Todo(Base):
#     __tablename__ = "todos"

#     id = Column(Integer, primary_key=True, index= True)
#     title= Column(String)
#     completed = Column(String)

# #create table 
# Base.metadata.create_all(bind=engine)


# def get_db():
#     db =sessionLocal()
#     try:
#         yield db
#     finally:
#         db.close()

# #Create API, create data
# @app.post("/todos")
# def create_todo(Title:str, db:Session=Depends(get_db)):
#     todo = Todo(title="title", completed="False")
#     #add object/row
#     db.add(todo)
#     #db save
#     db.commit()
#     #db refresh
#     db.refresh(todo)
#     return{
#         "message":"todo created", "data":todo
#     }

# #CRUD with databse(READ-FETCH data)- what is read, read al(fetch data), read one by id, testing with swaggerui and db, interview questions

# #Read all data
# @app.get("/todos")
# def get_todos(db:Session=Depends(get_db)):
#     todos=db.query(Todo).all()
#     return{
#         "Total":len(todos),
#         "data":todos
#     }

# #read by id
# @app.get("/todos/{todo_id}")
# def get_todo_by_id(todo_id:int, db:Session=Depends(get_db)):
#     todo=db.query(Todo).filter(Todo.id==todo_id).first()
#     if not todo:
#         raise HTTPException(
#             status_code=404,
#             detalis="Todo not found"
#         )
#     return todo

# #CRUD with Database (Update-update data)- what is update, flow of update api, tetsing with swagger ui and db, interview questions
# #update by id ( #why we passing todo in function?)
# @app.put("/todos/{todo_id}")
# def update_todo(todo_id:int,title:str, db: Session= Depends(get_db)):
#     todo = db.query(Todo).filter(Todo.id==todo_id).first()
#     if not todo:
#         raise HTTPExeption(status=404, details="todo not found")

#     todo.title=title
#     db.commit()
#     db.refresh(todo)
#     return{ 
#         "message":"todo updated",
#         "data":todo
#     }
# #Crud with databse- delete-remove data- what is delete, flow of delete api, testing, interview questions
# @app.delete("/todos/{todo_id}")
# def delete_by_id(todo_id:int, db:Session=Depends(get_db)):
#     todo = db.query(Todo).filter(Todo.id==todo_id).first()
#     if not todo:
#         raise HTTPExeption(status=404, details="todo not found")

#     db.delete(todo)
#     db.commit()
#     return{
#         "message":"todo deleted"
#     }

#     #interviw qustion-sqlalchemy make clean ,scalable , easy code
#     #what is Sqalcmey crud flow, why use filter, what is diff in commit and fliter, what delete do , what is http and why we pass ToDO in functions and what is that get_dod and how taht is working full trace






















# #Database Integration-#(SQLAlchemy)(Industrial)
# #What is SQLAlchemy, Install SQLAlchemy, Setup DB, Model(Table) Create, 
# #Table Create in DB, Connect FastAPI with DB, Interview questions

# # SQLalchemy is  SQllite ORM, JISKO USE KRKE FASTAPI CONNECT KRTE HAI DB SE
# # AND EASY QUERY LIKHTE H or , this is abstraction to SQL. WE DONT NEED TO WRITE SQL

# from sqlalchemy import create_engine,Column,Integer, String, Text
# from sqlalchemy.orm import sessionmaker, declarative_base, Session
# from fastapi import FastAPI, Depends

# app = FastAPI()

# #about session maker, declarative_base and create_engine
# #db url path - syntax what is what
# DATABASE_URL = "sqlite:///./test.db"

# #create_engine is a method to cretae db connection, what it can take as paramter?
# engine = create_engine(
#     DATABASE_URL,
#     connect_args={"check_same_thread":False}
# )

# #tells operation to db
# sessionLocal = sessionmaker(bind=engine)
# Base = declarative_base()

# class Todo(Base):
#     __tablename__ = "todos"

#     id = Column(Integer, primary_key=True, index= True)
#     title= Column(String)
#     completed = Column(Text)

# Base.metadata.create_all(bind=engine)


# def get_db():
#     db =sessionLocal()
#     try:
#         yield db
#     finally:
#         db.close()

# @app.get("/")
# def home(db: Session=Depends(get_db)):
#     return{
#         "message": "DB connected Fine"
#     }

# #question- what is sqllite(lightweight file based db for small aplication),
# #what is sqlalchemy(ORM that map pythob object with db tables), 
# #what is orm(orm is a way to connect or intract  with db trough python code , instead of writing sql query),












#Database Integration(SQLLite)
#what is SQLite(lightweight db, save data , no external libraary needed,  we will not use SQLite , 
#we will use SQLalchmy,)?, setup DB, connect FatAPI with DB, SQLite vs SQLAlchemy and its reason,

# import sqlite3
# from fastapi import FastAPI

# app= FastAPI()

# #create connection and pass file path and thread check
# conn = sqlite3.connect("test.db",check_same_thread=False)
# cursor = conn.cursor()  # get  object to run sqlquery

# #execute query
# cursor.execute("""
# CREATE TABLE IF NOT EXISTS todos(
#         id INTEGER PRIMARY KEY,
#         title TEXT,
#         completed TEXT
#     )
# """)

# conn.commit() #save in db

# @app.get("/")
# def home():
#     return{
#         "message":"SQLite Connected fine"
#     }




#SQLAlchemy- is a ORM(object relational mapping) jo sqlite k uper lga hota h, 
#sqlite automatic milta h, #
#SQLAlchmy library install kri padti h , SQLAlchemy python library hi use not
# raw query like sqlite,, SQLAlchemy se code clean rhega, sqlite se messay
# wanat to right sql then use sqlite , if not use SQLAlchemy



# #Middleware
# #What is middleware?, Logging middleware, Request/response flow, Interview questions

# # REQUEST / RESPONSE FLOW

# #   +----------+                +--------------+                +--------------+
# #   |          | --(1) request->|              | --(2) request->|              |
# #   |  CLIENT  |                |  MIDDLEWARE  |                |    HANDLER   |
# #   |          |<-(4) response--|              |<-(3) response--|              |
# #   +----------+                +--------------+                +--------------+
# #                               |<----------------- SERVER ------------------->|

# #   (1) client sends a request
# #   (2) middleware runs its "before" code, passes request to the handler (call_next)
# #   (3) handler returns a response to the middleware
# #   (4) middleware runs its "after" code, then sends the response to the client


# from fastapi import FastAPI,Request
# import time

# app = FastAPI()

# # @app.middleware("http")
# # async def my_middleware(request:Request, call_next):
# #     print("request recevied")
# #     await call_next(request)
# #     print("response sent")


# @app.middleware("http")
# async def log_middleware(request:Request, call_next):
#     start_time = time.time()
#     response = await call_next(request)
#     process_time = time.time()-start_time
#     print(f"Path:{request.url.path} | Time:{process_time}")
#     return response

# #Uses performance tracking, debugging, apimonitoring, auth check, rate limitter,logging, header removal , common logic run on every request


# #Interviw what is call_next and its role, why middleware async, what is diff in middleware and dependency, what is http that it take argument and htttp or https 









#Dependency Injection
#what is depends(), reusable logic, auth example intro, interview questions

# from fastapi import FastAPI, depends

# app = FastAPI()

# def verify_token(token:str= Header(None)):
#     if token != "mysecrettoken":
#         raise HTTPException(
#             status_code=401,
#             details="Unauthorized"
#         )
#     return {
#         "message":"Authorized"
#     }

# @app.get("/secure-data")
# def secure_data(user=Depends(verify_token)):
#     return{
#         "message":"Secure data accessed",
#         "user":user
#     }





# def get_current_user():
#     return{
#         "user":"shivam"
#     }

# @app.get("/profile")
# def profile(user=Depends(get_current_user)):
#     return user


# @app.get("/dashboard")
# def profile(user=Depends(get_current_user)):
#     return user



# def common_logic():
#     return{
#         "message":"common logic executed"
#     }

# @app.get("/home")
# def home(data=Depends(common_logic)):
#     return data



#Exception Hndling
#====================
#HTTPExeptoin, Custom exceptions, Global error handler, Interview questions

# from fastapi import FastAPI, HTTPException, Request
# from fastapi.responses import JSONResponse

# app = FastAPI()

# class UserNotFoundException(Exception):
#     def __init__(self, name:str):
#         self.name = name

# @app.exception_handler(UserNotFoundException)
# def user_not_found_handler(request:Request, exc: UserNotFoundException):
#     return JSONResponse(
#         status_code=404,
#         content={
#             "status":"error",
#             "message": f"User {exc.name} not found"
#         }
#     )

# @app.get("/user/{name}")
# def get_user(name:str):
#     if name !="shivam":        
#         raise UserNotFoundException(name)
#     return{

#         "name":name
#     }

    # Interviw question awhat is HTTPException, what is custom exception, global exception handler what is, what is benfit of global exception handler, http expection vs custom exception diff,, real world use case

# @app.get("/user/{user_id}")
# def get_user(user_id:int):
#     if user_id !=1:        
#         raise HTTPException(
#             status_code=404,
#             detail="User Not Found"
#         )
#     return{
#         "id":1,
#         "name":"Shivam"
#     }

#wha is dependency injection , what is work of Depends(), real use case, role of it in auth




#Status Code and Responses
#Http status code, Custom responses, 
#basic Error handling basics, Interview questions

#200- sucess, 201 creted, 400 bad request, 404 not found
# 500 internal server error

# from  fastapi import FastAPI, status, HTTPException
# from  pydantic import BaseModel

# app = FastAPI()

# @app.post("/create_users", status_code=status.HTTP_201_CREATED)
# def create_users():
#     return {
#         "message": "user created"
#     }

# @app.get("/users")
# def get_users():
#     return{
#         "status":"success",
#         "message":"User Fetched",
#         "data": {"name":"Shivam", "age":25}
#     }

# @app.get("/user/{user_id}")
# def get_user(user_id:int):
#     if user_id !=1:        
#         raise HTTPException(
#             status_code=404,
#             detail="User Not Found"
#         )
#     return{
#         "id":1,
#         "name":"Shivam"
#     }


#     #what is http status code, diff- status 200 and 201
#     #when 404 comes, what is HTTPExeption, what is benefit of custom reponse















#Response Models
#=====================
#response validation, Hide sensitive data,
#output formating, Interview questions


# from fastapi import FastAPI
# from pydantic import BaseModel

# app= FastAPI()

# class User(BaseModel):
#     name:str
#     age:int
#     password:str

# class UserResponse(BaseModel):
#     name:str
#     age:int

# @app.get("/users", response_model=UserResponse)
# def get_user():
#     return{
#         "name":"shivam",
#         "age":"25",
#         "password":"12345"

#     }

#     #inter quesion what is reponse model , how to use it and why, how u will hide sensitive data, how fastpai  validate reponse, what is diff between request and reponse model


















#Path + Query + Body combo
#============================
#

# from fastapi import FastAPI
# from pydantic import BaseModel

# app = FastAPI()

# Users = []

# class User(BaseModel):
#     name:str
#     agen:int

# @app.post("/users")
# def create_user(user:User):
#     users.append(user)
#     return {
#         "messsage": "User created"
#         "data":user
    
#     }

# @app.put("/users/{user_id}")
# def update_user(user_id:int, updated_user:User, notify:bool=False):
#     if user_id < len(users):
#         users[user_id]= updated_user
#         return {
#             "message":"user updated",
#             "notify":notify,
#             "data":updated_user
#         }







# #CRUD aplication
# #=================
# from fastapi import FastAPI
# from pydantic import BaseModel

# app = FastAPI()

# #empty todo list
# todos= []

# #schema defination of todo
# class ToDo(BaseModel):
#     id:int
#     title:str
#     completed:bool

# #create todo
# @app.post("/todos")
# def create_todo(todo:ToDo): 
#     todos.append(todo)
#     return {"message":"ToDo added", "data":todo}

# #get all todo
# @app.get("/todos")
# def get_todos():
#     return todos

# #GET todo by id
# @app.get("/todos/{todo_id}")
# def get_todo_byid(todo_id: int):
#     for todo in todos:
#         if todo.id == todo_id:
#             return todo
#     return{"error": "todo not found"}

# #UPDATE todo by id
# @app.put("/todos/{todo_id}")
# def update_todo(todo_id:int, updated_todo:ToDo):
#     for index,todo in enumerate(todos):
#         if todo.id == todo_id:
            
#             todos[index]=updated_todo
#             return {
#                 "message":"todo updated",
#                 "data":updated_todo
#             }
#     return {
#         "message":"update failed no todo found"
#     }

# #Delete by id
# @app.delete("/todo/{todo_id}")
# def delete_by_id(todo_id:int):
#     for index,todo in enumerate(todos):
#         if todo_id == todo.id:
#             todos.pop(index)
#             return {"message": "data deleted"}
#     return {"error": "data not found"}















#7 Nested pydantic

# from fastapi import FastAPI
# from pydantic import BaseModel

# class Address(BaseModel):
#     city:str
#     pin:int
    
# class User(BaseModel):
#     name:str
#     age:int
#     address: Address

# app = FastAPI()

# @app.post("/create-user")
# def create_user(user:User):
#     return {
#         "message": "user details",
#          "data": user
#     }



#Pydantic validation

# from fastapi import FastAPI
# from pydantic import BaseModel

# class User(BaseModel):
#     name:str
#     age:int

# app = FastAPI()

# @app.post("/create-user")
# def create_user(user:User):
#     return {
#         "message": "user details",
#          "data": user
#     }

#5#Reuqst body

# from fastapi import FastAPI

# app = FastAPI()

# @app.post("/create-user")
# def create_user(user:dict):
#     return {
#         "message": "user details",
#          "data": user
#     }


# #4. Query parameter routes=============

# from fastapi import FastAPI

# app = FastAPI()

# @app.get("/user")
# def get_users(name):
#     return {"name":name}

# #Users- optional query parameter
# @app.get("/users")
# def get_users(name: str="None"):
#     return {"name":name}

# #Default value
# @app.get("/products")
# def get_users(limit: int=10):
#     return {"limit":limit}

# #Multi query parameter
# @app.get("/items")
# def get_users(name: str=None, price: int=0):
#     return {
#         "name":name,
#         "price":price
#     }




# #3. Dynamic routes=============
# #2. Get endpoints=====================
# from fastapi import FastAPI

# app = FastAPI()

# #Users
# @app.get("/users/{user_id}")
# def home(user_id: int):
#     return {"user_id":user_id}





#2. Get endpoints=====================
# from fastapi import FastAPI

# app = FastAPI()

# #Home Page
# @app.get("/")
# def home():
#     return {"home":"welcome to home page"}

# @app.get("/about")
# def about():
#     return{"messae":"this is about page"}

# @app.get("/user")
# def users():
#     return {"users":"['shivam', Shilpa]"}




#First thing=====================
# from fastapi import FastAPI

# app = FastAPI()

# @app.get("/")
# def home():
#     return {"message":"Hello Shivam"}
