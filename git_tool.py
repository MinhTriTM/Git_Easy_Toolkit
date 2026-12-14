import os
import re
import subprocess
import sys
from urllib.parse import urlparse

# Khai báo mã màu ANSI cho Terminal (hoạt động trên Mac, Linux và Windows Terminal)
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

def clear_screen():
    subprocess.run(['cmd', '/c', 'cls'] if os.name == 'nt' else ['clear'], shell=False, check=False)

def print_header():
    clear_screen()
    print(f"{Colors.GREEN}{Colors.BOLD}===================================================={Colors.ENDC}")
    print(f"{Colors.GREEN}{Colors.BOLD}       GIT AUTO TOOLKIT (CROSS-PLATFORM)            {Colors.ENDC}")
    print(f"{Colors.GREEN}{Colors.BOLD}===================================================={Colors.ENDC}")
    print()


_BRANCH_RE = re.compile(r'^[A-Za-z0-9][A-Za-z0-9._/-]*$')
_SCP_RE = re.compile(r'^[A-Za-z0-9._-]+@[A-Za-z0-9.-]+:[A-Za-z0-9._~/-]+$')
_URL_FORBIDDEN = set(' \t\r\n"\'`$;&|<>(){}^\\')

def validate_branch(branch):
    """Chi chap nhan ten nhanh an toan; tu choi option injection / ky tu shell."""
    if not branch or not _BRANCH_RE.fullmatch(branch):
        return False
    if '..' in branch or '//' in branch or '@{' in branch:
        return False
    if branch.endswith(('/', '.', '.lock')) or '/.' in branch:
        return False
    return True

def validate_repo_url(url):
    """Chi chap nhan URL https/http/git/ssh hoac dang scp git@host:path."""
    if not url or url.startswith('-') or any(c in _URL_FORBIDDEN for c in url):
        return False
    if '://' in url:
        parsed = urlparse(url)
        return parsed.scheme in ('https', 'http', 'git', 'ssh') and bool(parsed.netloc) and bool(parsed.path.strip('/'))
    return bool(_SCP_RE.fullmatch(url))

def run_git_command(command, error_msg):
    if not isinstance(command, (list, tuple)) or not command or not all(isinstance(a, str) for a in command):
        print(f"\n{Colors.FAIL}[LỖI] Lệnh Git không hợp lệ (phải là danh sách đối số).{Colors.ENDC}")
        return False
    try:
        # Danh sach doi so + shell=False: URL/branch/message luon la mot doi so duy nhat.
        subprocess.run(list(command), shell=False, check=True)
        return True
    except (subprocess.CalledProcessError, OSError) as e:
        print(f"\n{Colors.FAIL}[LỖI] {error_msg}{Colors.ENDC}")
        return False

def get_target_dir():
    while True:
        target_dir = input(f"{Colors.CYAN}>> Nhập đường dẫn thư mục làm việc (VD: D:\\MyProject hoặc /Users/name/project): {Colors.ENDC}").strip()
        
        # Nếu người dùng kéo thả thư mục vào Terminal, có thể nó bị bọc trong dấu nháy kép
        if target_dir.startswith('"') and target_dir.endswith('"'):
            target_dir = target_dir[1:-1]
        elif target_dir.startswith("'") and target_dir.endswith("'"):
            target_dir = target_dir[1:-1]
            
        if os.path.isdir(target_dir):
            return target_dir
        else:
            print(f"{Colors.WARNING}[CẢNH BÁO] Thư mục '{target_dir}' không tồn tại! Vui lòng nhập lại.{Colors.ENDC}")

def menu_loop(target_dir):
    while True:
        print_header()
        print(f"{Colors.BLUE}ĐƯỜNG DẪN HIỆN TẠI: {target_dir}{Colors.ENDC}")
        print(f"{Colors.GREEN}===================================================={Colors.ENDC}")
        print("CHỌN HÀNH ĐỘNG GIT BẠN MUỐN THỰC HIỆN:")
        print("[1] Clone (Tải project mới từ Github về thư mục này)")
        print("[2] Pull  (Cập nhật code mới nhất từ Github về máy)")
        print("[3] Push  (Lưu thay đổi và Đẩy code lên Github)")
        print("[4] Chọn lại thư mục khác")
        print("[5] Thoát chương trình")
        print(f"{Colors.GREEN}===================================================={Colors.ENDC}")
        
        action = input(f"{Colors.CYAN}>> Nhập số (1/2/3/4/5): {Colors.ENDC}").strip()
        
        if action == '1':
            repo_url = input(f"\n{Colors.CYAN}>> Nhập URL của Repository (VD: https://github.com/.../repo.git): {Colors.ENDC}").strip()
            if repo_url and not validate_repo_url(repo_url):
                print(f"{Colors.FAIL}[LỖI] URL không hợp lệ. Chỉ chấp nhận https/http/git/ssh hoặc git@host:path, không chứa khoảng trắng/ký tự shell.{Colors.ENDC}")
            elif repo_url:
                print(f"\n{Colors.BLUE}[TIẾN TRÌNH] Đang thực hiện Git Clone...{Colors.ENDC}")
                os.chdir(target_dir)
                if run_git_command(['git', 'clone', '--', repo_url, '.'], "Clone thất bại. Thư mục có thể không trống hoặc URL sai."):
                    print(f"{Colors.GREEN}[THÀNH CÔNG] Đã tải source code về máy!{Colors.ENDC}")
            input(f"\n{Colors.WARNING}Nhấn Enter để quay lại Menu...{Colors.ENDC}")
            
        elif action == '2':
            branch = input(f"\n{Colors.CYAN}>> Nhập tên nhánh muốn Pull [Mặc định: main]: {Colors.ENDC}").strip()
            if not branch: branch = "main"
            if not validate_branch(branch):
                print(f"{Colors.FAIL}[LỖI] Tên nhánh không hợp lệ.{Colors.ENDC}")
                input(f"\n{Colors.WARNING}Nhấn Enter để quay lại Menu...{Colors.ENDC}")
                continue
            print(f"\n{Colors.BLUE}[TIẾN TRÌNH] Đang thực hiện Git Pull từ nhánh '{branch}'...{Colors.ENDC}")
            os.chdir(target_dir)
            if run_git_command(['git', 'pull', 'origin', branch], "Pull thất bại. Vui lòng kiểm tra lại kết nối hoặc conflict."):
                print(f"{Colors.GREEN}[THÀNH CÔNG] Đã cập nhật code mới nhất!{Colors.ENDC}")
            input(f"\n{Colors.WARNING}Nhấn Enter để quay lại Menu...{Colors.ENDC}")
            
        elif action == '3':
            commit_msg = input(f"\n{Colors.CYAN}>> Nhập lời nhắn (Commit Message): {Colors.ENDC}").strip()
            if not commit_msg: commit_msg = "Auto commit"
            
            branch = input(f"{Colors.CYAN}>> Nhập tên nhánh muốn Push [Mặc định: main]: {Colors.ENDC}").strip()
            if not branch: branch = "main"
            if not validate_branch(branch):
                print(f"{Colors.FAIL}[LỖI] Tên nhánh không hợp lệ.{Colors.ENDC}")
                input(f"\n{Colors.WARNING}Nhấn Enter để quay lại Menu...{Colors.ENDC}")
                continue
            
            print(f"\n{Colors.BLUE}[TIẾN TRÌNH] Đang thực hiện chuỗi lệnh Push...{Colors.ENDC}")
            os.chdir(target_dir)
            
            print(f"\n{Colors.BOLD}1. Thực hiện: git add .{Colors.ENDC}")
            run_git_command(['git', 'add', '.'], "Lỗi khi add file.")
            
            print(f"\n{Colors.BOLD}2. Thực hiện: git commit -m \"{commit_msg}\"{Colors.ENDC}")
            # Lệnh commit có thể trả về lỗi nếu không có gì thay đổi, ta cho qua
            subprocess.run(['git', 'commit', '-m', commit_msg], shell=False)
            
            print(f"\n{Colors.BOLD}3. Thực hiện: git push origin \"{branch}\"{Colors.ENDC}")
            if run_git_command(['git', 'push', 'origin', branch], "Push thất bại. Bạn có quyền ghi (write access) hoặc cần pull trước không?"):
                print(f"\n{Colors.GREEN}[THÀNH CÔNG] Đã đẩy code lên Github an toàn!{Colors.ENDC}")
                
            input(f"\n{Colors.WARNING}Nhấn Enter để quay lại Menu...{Colors.ENDC}")
            
        elif action == '4':
            return True # Trả về True để quay lại vòng lặp ngoài cùng (chọn thư mục)
            
        elif action == '5':
            print(f"\n{Colors.GREEN}Cảm ơn bạn đã sử dụng Tool. Hẹn gặp lại!{Colors.ENDC}")
            sys.exit(0)
            
        else:
            print(f"\n{Colors.FAIL}[LỖI] Lựa chọn không hợp lệ! Vui lòng nhập số từ 1 đến 5.{Colors.ENDC}")
            input(f"{Colors.WARNING}Nhấn Enter để thử lại...{Colors.ENDC}")

if __name__ == "__main__":
    # Kích hoạt ANSI escape sequence trên Windows (CMD cũ)
    if os.name == 'nt':
        subprocess.run(['cmd', '/c', 'color'], shell=False, check=False)
        
    try:
        while True:
            print_header()
            target_directory = get_target_dir()
            # Nếu menu_loop trả về False hoặc bị thoát ngang, vòng lặp này sẽ chạy lại
            change_dir_request = menu_loop(target_directory)
            if not change_dir_request:
                break
    except KeyboardInterrupt:
        print(f"\n\n{Colors.WARNING}Đã hủy bởi người dùng (Ctrl+C). Thoát chương trình.{Colors.ENDC}")
        sys.exit(0)
