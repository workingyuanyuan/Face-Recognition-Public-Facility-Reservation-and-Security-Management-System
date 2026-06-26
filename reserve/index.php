<html>
        <head>    
        </head>
        <?php
// Initialize the session
session_start();
 
// Check if the user is already logged in, if yes then redirect him to welcome page
if(isset($_SESSION["loggedin"]) && $_SESSION["loggedin"] === true){
    header("location:index01.php");
    exit;  //記得要跳出來，不然會重複轉址過多次
}
?>
<!DOCTYPE html>
<!DOCTYPE html>
<html>
<head>
    <style>
           body {
            background-image: url(https://wallpx.com/image/2021/01/anime-house-stairs-interior.jpg);
            background-repeat: no-repeat;
            background-attachment: fixed;
            background-position: center;
            background-size: cover;
            margin: 0;
            padding: 0;
            font-family: Arial, sans-serif;
        }
        .dowebok {
            background: rgba(255, 255, 255, 0.8);
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 0 10px rgba(0, 0, 0, 0.5);
            max-width: 300px;
            margin: 0 auto;
            text-align: center;
        }

        .form-item {
            margin: 10px 0;
        }

        input[type="text"],
        input[type="password"] {
            width: 100%;
            padding: 10px;
            border: 1px solid #ccc;
            border-radius: 5px;
        }

        #submit {
            background-color: #007bff;
            color: #fff;
            padding: 10px 20px;
            border: none;
            border-radius: 5px;
            cursor: pointer;
        }

        .reg-bar {
            margin-top: 10px;
        }

        .reg,
        .forget {
            text-decoration: none;
            margin: 0 10px;
        }

        h1 {
            text-align: center;
            color: #fff; /* 修改標題顏色 */
        }

        h2 {
            text-align: center;
            color: #fff; /* 修改副標題顏色 */
        }
    </style>
</head>
<body>
    <div style="height: 180px;"></div>
    <h1>Log In</h1>
    <div class="dowebok">
        <form method="post" action="log_login.php">
            <div class="form-item">
                <p class="tip">帳號</p> 
                <input id="username" type="text" autocomplete="off" name="username" placeholder="username">
                
            </div>
            <div class="form-item">
                 <p class="tip">密碼</p>
                <input id="password" type="password" autocomplete="off" name="password" placeholder="password">
               
            </div>
            <div class="form-item"><button id="submit" type="submit" name="submit">登 錄</button></div>
        </form>
    </div>
</body>
</html>