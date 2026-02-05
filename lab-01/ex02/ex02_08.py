def chia_het_cho_5(so_nhi_phan):
# Chuyển số nhị phân sang số thập phân
    so_thap_phan = int(so_nhi_phan, 2)
# Kiểm tra xem số thập phân có chia hết cho 5 không
    if so_thap_phan % 5 == 0:
        return True
    else:
        return False
chui_so_nhi_phan = input("Nhập chuỗi số nhị phân (phân tách bởi dấu phẩy): ")