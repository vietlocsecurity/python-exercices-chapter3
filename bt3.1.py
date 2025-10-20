#Bài 1: Xử lý ngoại lệ FileNotFoundError:
#Lỗi này xuất hiện khi mở 1 file mà không tồn tại. Không tồn tại có thể do file chưa được tạo hoặc đường dẫn đến file không đúng.
filename = 'alice.txt'
try:
    with open(filename) as f_obj:
         contents = f_obj.read()
except FileNotFoundError:
     msg = "File " + filename + " không tồn tại."
     print(msg)
