<?php
session_start();
$username = $_SESSION['username'];
$host = 'localhost';
$dbuser = 'root';
$dbpassword = '';
$dbname = 'face';

// 資料庫連線
$link = mysqli_connect($host, $dbuser, $dbpassword, $dbname);
if (!$link) {
    die('無法連接資料庫: ' . mysqli_connect_error());
}

// 處理刪除操作
if ($_SERVER["REQUEST_METHOD"] == "POST" && isset($_POST['delete_id'])) {
    // 檢查是否提交了刪除操作
    if (!empty($_POST['delete_id'])) {
        $deleteId = $_POST['delete_id'];

        // 執行刪除操作
        $deleteSql = "DELETE FROM reserve WHERE start = '$deleteId' AND name = '$username'";
        if (mysqli_query($link, $deleteSql)) {
            // 刪除成功
        } else {
            echo "刪除資料時發生錯誤：" . mysqli_error($link);
        }
    }
}

// 用户的預約信息
$userReservationsSql = "SELECT * FROM reserve WHERE name = '$username' AND end >= NOW() ORDER BY start LIMIT 10";
$userReservationsResult = mysqli_query($link, $userReservationsSql);
?>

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
            color: #fff;
        }

        .container {
            max-width: 800px;
            margin: 80px auto;
            padding: 20px;
            background: rgba(255, 255, 255, 0.8);
            border-radius: 10px;
            box-shadow: 0 0 10px rgba(0, 0, 0, 0.5);
            text-align: center;
        }

        .header {
            font-size: 25px;
            margin-bottom: 20px;
            color: #000;
        }

        table {
            width: 100%;
        }

        table th {
            background-color: #333;
            color: #fff;
        }

        table td {
            padding: 10px;
        }

        select, input[type="date"], input[type="time"] {
            width: 100%;
            padding: 10px;
            border: 1px solid #000;
            border-radius: 5px;
            background: #fff;
            color: #000;
        }

        button {
            background-color: #fff;
            color: #000;
            font-size: 30px;
            padding: 10px 20px;
            border: none;
            border-radius: 5px;
        }

        .success-message {
            position: absolute;
            top: 10px;
            left: 10px;
            background-color: green;
            color: white;
            padding: 10px;
            border-radius: 5px;
            display: none;
        }
    </style>
</head>
<body>
    <div class="success-message" id="successMessage">預約成功！</div>
    <center>
        <div style="display: flex;">
            <a href="contact.php"><button style="margin-right: 10px; font-size: 19px; padding: 5px 10px;font-weight: bold;">聯絡</button></a>
            <a href="log_logout.php"><button style="margin-right: 10x; font-size: 19px; padding: 5px 10px;font-weight: bold;">登出</button></a>
        </div>
        <div style="height:50px;"></div>
        <div class="container" style="margin: 20px;">
            <div class="header"><b>新增預約</b></div>
            <table>
                <tr>
                    <th>預約地點</th>
                    <th>預約日期</th>
                    <th>開始時間</th>
                    <th>結束時間</th>
                </tr>
                <form method="POST" action="addreserve.php">
                    <input type="hidden" name="id" value="<?php echo $id; ?>">
                    <input type="hidden" name="username" value="<?php echo $username; ?>">
                    <tr>
                        <td>
                            <select name="place">
                                <option value="Meeting Room">Meeting Room</option>
                                <option value="gym">gym</option>
                                <option value="Snooker room">Snooker room</option>
                                <option value="Cinema">Cinema</option>
                                <option value="Swimming pool">Swimming pool</option>
                            </select>
                        </td>
                        <td><input type="date" name="date"></td>
                        <td><input type="time" name="sttime" value="<?php echo date('H:i'); ?>"></td>
                        <td><input type="time" name="edtime"></td>
                        <td><input type="submit" value="送出" onclick="showSuccessMessage()"></td>
                    </tr>
                </form>
            </table>
        </div>
        <div class="container" style="margin: 20px;">
            <div class="header"><b>我的預約</b></div>
            <table>
                <tr>
                    <th></th>
                    <th>預約地點</th>
                    <th>開始時間</th>
                    <th>結束時間</th>
                    <th>操作</th>
                </tr>
                <?php
              $i = 0;
              while ($row = mysqli_fetch_assoc($userReservationsResult)) {
                  $i++;
                  echo "<tr Align=center>";
                  echo "<th >" . '<span style="color: white;"> ' . $i . "</th>";
                  echo "<td >" . '<span style="color: black; font-weight:bold;"> ' . $row['place'] . "</td>";
                  echo "<td >" . '<span style="color: black; font-weight:bold;"> ' . $row['start'] . "</td>";
                  echo "<td >" . '<span style="color: black; font-weight:bold;"> ' . $row['end'] . "</td>";
                  echo "<td ><form method='POST' action='" . $_SERVER['PHP_SELF'] . "'><input type='hidden' name='delete_id' value='" . $row['start'] . "'><input type='submit' value='刪除'></form></td>";
                  echo "</tr>";
                  }
              ?>
            
            </table>
        </div>
    </center>

    <script>
        function showSuccess
