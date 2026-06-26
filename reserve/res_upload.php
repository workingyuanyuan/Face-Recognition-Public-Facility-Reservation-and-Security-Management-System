<?php
if(isset($_POST['imageData'])) {
    $imgData = $_POST['imageData'];

    // 將照片存儲在伺服器上的指定路徑
    $imgName = time() . '.jpg'; // 以時間戳作為照片名稱
    $imgPath = 'uploads/' . $imgName; // 指定儲存路徑

    // 移除圖像資料開頭的不必要字串
    $imgData = str_replace('data:image/jpeg;base64,', '', $imgData);

    // 解碼圖像資料
    $imgData = base64_decode($imgData);

    // 將圖像資料存儲到檔案中
    file_put_contents($imgPath, $imgData);

    echo "照片已上傳";
} else {
    echo "發生錯誤，請稍後再試";
}
?>