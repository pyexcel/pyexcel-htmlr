import os

import pyexcel as p


def test_htmlr():
    sheet = p.Sheet([[1]])
    sheet2 = p.Sheet()
    x = sheet.html
    sheet2.html = x
    assert sheet2[0, 0] == 1


def test_html_html():
    sheet = p.get_sheet(file_name=get_fixture("html.html"))
    assert sheet.number_of_rows() == 200
    assert sheet[0, 0] == "HDI Rank"
    assert sheet[0, 1] == "Country"
    assert sheet[0, 4] == 2010


def test_table_names():
    book = p.get_book(file_name=get_fixture("html.html"))
    assert book[0].name == "Table 1"
    assert book[1].name == "Table 2"
    assert book[2].name == "Table 3"


def test_invisible_text_html():
    sheet = p.get_sheet(file_name=get_fixture("invisible_text.html"))
    assert sheet.number_of_rows() == 4
    assert sheet[1, 5] == "1 July 1879"


def test_complex_html():
    book = p.get_book(file_name=get_fixture("complex.html"))
    assert book[0].number_of_rows() == 1
    assert book[0][0, 0] == "headfootbody"


def test_nested_table_cells_stay_in_their_own_sheet():
    html = (
        "<table><tr><th>Details</th><th>Total</th></tr>"
        "<tr><td><table><tr><th>Units</th><td>3</td></tr>"
        "</table></td><td>90</td></tr></table>"
    )
    book = p.get_book(file_content=html, file_type="html")
    assert book[0].to_array() == [["Details", "Total"], ["Units3", 90]]
    assert book[1].to_array() == [["Units", 3]]


def test_infinity_is_text():
    html = (
        "<table><tr><td>Infinity</td><td>-inf</td><td>1e999</td>"
        "<td>1.5</td><td>nan</td></tr></table>"
    )
    sheet = p.get_sheet(file_content=html, file_type="html")
    assert sheet.row[0] == ["Infinity", "-inf", "1e999", 1.5, "nan"]

    sheet = p.get_sheet(
        file_content=html, file_type="html", ignore_infinity=False
    )
    infinity = float("inf")
    assert sheet.row[0] == [infinity, -infinity, infinity, 1.5, "nan"]


def test_span():
    sheet = p.get_sheet(file_name=get_fixture("rowcolspan.html"))
    print(sheet)
    assert sheet[0, 0] == "05"
    assert sheet[2, 0] == 25
    assert sheet[2, 4] == 29
    assert sheet[3, 0] == ""
    assert sheet[3, 1] == 36
    assert sheet[3, 4] == 39
    assert sheet[6, 1] == 66
    assert sheet[7, 4] == 79
    assert sheet[8, 4] == 89


def get_fixture(file_name):
    return os.path.join("tests", "fixtures", file_name)
