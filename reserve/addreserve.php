<html>
<body>
<div class="main">
<?php 
	session_start();
	#$name=$_SESSION["name"];
	$username=$_SESSION['username'];
	$host='localhost';
	$dbuser='root';
	$dbpassword='';
	$dbname='face';
	 // 資料庫連線
	$link = mysqli_connect($host, $dbuser, $dbpassword, $dbname);
		if (!$link) {
			die('無法連接資料庫: ' . mysqli_connect_error());
		}

	$place = $_POST['place'];
	$date = $_POST['date'];
	$sttime = $_POST['sttime'];
	$edtime = $_POST['edtime'];

	if ( $place == null  || $date == null || $sttime == null || $edtime == null) {
		echo "<script> alert(' 以上皆為必填欄位 '); parent.location.href='reserve.php'; </script>";
		exit();
	} else {
		$stdatetime = $date . ' ' .$sttime;
		$eddatetime = $date . ' ' .$edtime;
		// 判斷開始時間是否大於結束時間
		if (strtotime($stdatetime) >= strtotime($eddatetime)) {
			echo "<script> alert('開始時間必須小於結束時間'); parent.location.href='reserve.php'; </script>";
			exit();
		}
		$Object = new DateTime();  
		$DateAndTime = $Object->format("d-m-Y h:i:s");  
		//判斷開始時間是否大於當前時間
		if (strtotime($stdatetime) <= strtotime($DateAndTime)) {
			echo "<script> alert('不能預約過去的時段'); parent.location.href='reserve.php'; </script>";
			exit();
		}

		// 檢查是否有重複預約時間
		$checkSql = "SELECT * FROM reserve WHERE name = '$username' AND ((start <= '$stdatetime' AND end >= '$stdatetime') OR (start <= '$eddatetime' AND end >= '$eddatetime'))";
		$checkResult = mysqli_query($link, $checkSql);
		
		if (mysqli_num_rows($checkResult) > 0) {
			echo "<script> alert('已有重複的預約時間'); parent.location.href='reserve.php'; </script>";
			exit();
		}
		
		$sql = "INSERT INTO reserve ( name, place, start, end)
			VALUES ('".$username."', '".$place."', '".$stdatetime."', '".$eddatetime."')";
		if (mysqli_query($link, $sql)) {
			header("location: reserve.php");
			exit();
		} else {
			header("location: reserve.php");
			exit();
		}
}

mysqli_close($link);

?>


</div>
</body>
</html>

