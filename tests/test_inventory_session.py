import allure


@allure.title("TC05: Session reuse từ storage state, vào thẳng trang Inventory, bỏ qua bước login (Reuse saved session)")
def test_inventory_with_saved_session(logged_in_inventory_page):
    """TC05: Nạp storage state (data/state.json) và kiểm tra trang sản phẩm."""
    page = logged_in_inventory_page

    assert "inventory.html" in page.get_url()
    assert page.is_inventory_displayed()
    assert page.get_header_title() == "Products"
    assert page.get_items_count() == 6
