$(document).ready(function() {
    // 取得video元素
    var video = document.getElementById('video');

    // 兼容不同的瀏覽器
    navigator.mediaDevices.getUserMedia({ video: true })
    .then(function(stream) {
        video.srcObject = stream;
        video.play();
    })
    .catch(function(err) {
        console.log("An error occurred: " + err);
    });

    // 取得canvas元素
    var canvas = document.getElementById('canvas');
    var context = canvas.getContext('2d');

    // 取得snap按鈕元素
    var snap = document.getElementById('snap');

    // 當按下snap按鈕時，拍攝照片
    snap.addEventListener("click", function() {
        context.drawImage(video, 0, 0, 640, 480);
        var imgData = canvas.toDataURL('image/jpeg');
        
        // 上傳照片
        $.ajax({
            type: "POST",
            url: "res_upload.php",
            data: {imageData: imgData},
            success: function(response) {
                console.log(response);
            }
        });
    });
});
