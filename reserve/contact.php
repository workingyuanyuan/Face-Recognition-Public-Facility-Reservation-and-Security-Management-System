<script>
 
    //按下傳送按鈕後執行
    function submitHandler(){
        var to = "s08353038@go.thu.edu.tw";//寫死的傳送對象 就是公司的信箱 不會顯示在網頁上
        var subject = subText.value;
//把user填的資料都塞到 mail body 中
        var body = ""+bodyText.value+'%0A%0A%0A';//%0A是換行 換了三行
            body += "From："+nameText.value+'%0A';
            body += "Email："+emailText.value+'%0A';
            body += "Tel："+telText.value;
//傳送的主要程式碼
        mailTo.href="mailto:"+to+"?subject="+subject+"&body="+body;
        mailTo.click();
    }
</script>

<body>
    <button><a style="font-size:15px; color:#000000; text-shadow: 0 1px 1px #FFFFFF;" href="reserve.php">返回</a></button>
<div>
  <center>
  <div data-role="header"  style="color:#000000; text-shadow: 0 1px 1px #FFFFFF;">
		<h1>聯絡我們</h1>
	</div>
 <form   enctype="text/plain" accept-charset="utf-8">
    <!-- 寄件者姓名    -->
     <p><input id="nameText" type="text" name="Name"  value size="60" placeholder="姓名(name)" required></p>  <!-- required 必填欄位 ，placeholder 預設內容--> 
     
     <!-- 寄件者email -->
     <p><input id="emailText" type="email" name="Email"  value size="60" placeholder="Email" required></p>
     
     <!-- 寄件者電話 -->
     <p><input id="telText"type="tel" name="Phone"  value size="60" aria-invalid="false" placeholder="電話(phone)" required></p>
     
     <!-- 郵件主旨 -->
     <p><input  id="subText" type="text" name="Subject"  value size="60" aria-invalid="false" placeholder="主旨(subject)" required></p>
             
     <!-- 郵件內容 -->
     <p><textarea id="bodyText" name="your-message" cols="40" rows="10"  aria-required="true" aria-invalid="false" placeholder="你的訊息(Your Message)" required></textarea></p>
     
     <!-- 傳送按鈕 -->
     <div>
         <input type="button" value="送出訊息" onclick="submitHandler();">
         <a id="mailTo"></a>
     </div>
 </form>
 </center>
</div>
</body>