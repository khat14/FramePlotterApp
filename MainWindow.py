# final submission
from PyQt5.QtWidgets import (
    QMainWindow,
    QWidget,
    QGridLayout,
    QCheckBox,
    QComboBox,
    QSlider,
    QLabel,
    QPushButton,
    QAction,
    QFileDialog,
    QDialog,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QMessageBox
)

from PyQt5.QtCore import Qt

from frame_model import FrameModel
from frame_plot import FramePlot


class MainWindow(QMainWindow):

    def __init__(self):

        super().__init__()

        self.setWindowTitle("Frame Plotting App")

        self.resize(1000, 700)

        self.model = FrameModel()

        self.frame_plot = FramePlot(self.model)

        self.create_widgets()
        self.create_layout()
        self.create_menus()
        self.connect_signals()

    def create_widgets(self):
        self.undeformed_checkbox = QCheckBox(
            "Show undeformed"
        )

        self.deformed_checkbox = QCheckBox(
            "Show deformed"
        )

        self.node_checkbox = QCheckBox(
            "Label nodes"
        )

        self.member_checkbox = QCheckBox(
            "Label members"
        )

        self.undeformed_checkbox.setChecked(True)

        self.time_combobox = QComboBox()

        self.scale_slider = QSlider(Qt.Horizontal)

        self.scale_slider.setMinimum(0)
        self.scale_slider.setMaximum(300)
        self.scale_slider.setValue(1)

        self.scale_label = QLabel("Scale: 1")

        self.pdf_button = QPushButton("Export PDF")

        self.png_button = QPushButton("Export PNG")
        pass

    def create_layout(self):
        central_widget = QWidget()

        layout = QGridLayout()

        # Row 0

        layout.addWidget(
            self.undeformed_checkbox, 0, 0
        )

        layout.addWidget(
            self.deformed_checkbox, 0, 1
        )

        layout.addWidget(
            self.node_checkbox, 0, 2
        )

        layout.addWidget(
            self.member_checkbox, 0, 3
        )

        layout.addWidget(
            self.time_combobox, 0, 4
        )

        # Row 1

        layout.addWidget(
            self.frame_plot, 1, 0, 1, 5
        )

        # Row 2

        layout.addWidget(
            self.scale_label, 2, 0
        )

        layout.addWidget(
            self.scale_slider, 2, 1, 1, 2
        )

        layout.addWidget(
            self.pdf_button, 2, 3
        )

        layout.addWidget(
            self.png_button, 2, 4
        )

        layout.setRowStretch(1, 1)

        central_widget.setLayout(layout)

        self.setCentralWidget(central_widget)
        pass

    def create_menus(self):
        menu_bar = self.menuBar()

        database_menu = menu_bar.addMenu("Database")

        self.load_action = QAction("Load Excel", self)

        database_menu.addAction(self.load_action)

        view_menu = menu_bar.addMenu("View")

        self.nodes_action = QAction("List Nodes", self)

        self.members_action = QAction("List Members", self)

        view_menu.addAction(self.nodes_action)

        view_menu.addAction(self.members_action)
        pass

    def connect_signals(self):
        self.load_action.triggered.connect(
            self.load_excel
        )

        self.undeformed_checkbox.stateChanged.connect(
            self.update_plot
        )

        self.deformed_checkbox.stateChanged.connect(
            self.update_plot
        )

        self.node_checkbox.stateChanged.connect(
            self.update_plot
        )

        self.member_checkbox.stateChanged.connect(
            self.update_plot
        )

        self.time_combobox.currentIndexChanged.connect(
            self.update_plot
        )

        self.scale_slider.valueChanged.connect(
            self.update_plot
        )

        self.nodes_action.triggered.connect(
            self.show_nodes
        )

        self.members_action.triggered.connect(
            self.show_members
        )

        self.pdf_button.clicked.connect(
            self.export_pdf
        )

        self.png_button.clicked.connect(
            self.export_png
        )
        pass


    def load_excel(self):

        filename, file_type = QFileDialog.getOpenFileName(
            self,
            "Open Excel File",
            "",
            "Excel Files (*.xlsx)"
        )

        if filename == "":
            return

        # read the workbook

        self.model.load_excel(filename)

        # temporarily stop combo box signals

        self.time_combobox.blockSignals(True)

        self.time_combobox.clear()

        # add all available time steps

        for time in self.model.get_times():
            self.time_combobox.addItem(
                str(time), time
            )

        # allow combo box signals again

        self.time_combobox.blockSignals(False)

        self.update_plot()
        pass


    def update_plot(self):

        # check whether data has been loaded

        if self.model.nodes.empty:
            return

        # get the selected time from combo box

        time = self.time_combobox.currentData()

        if time is None:
            return

        # get the deformation scale factor

        scale = self.scale_slider.value()

        self.scale_label.setText(
            "Scale: " + str(scale)
        )

        # get the checkbox settings

        show_undeformed = (
            self.undeformed_checkbox.isChecked()
        )

        show_deformed = (
            self.deformed_checkbox.isChecked()
        )

        label_nodes = self.node_checkbox.isChecked()

        label_members = self.member_checkbox.isChecked()

        # update plot

        self.frame_plot.plot_frame(
            time,
            scale,
            show_undeformed,
            show_deformed,
            label_nodes,
            label_members
        )
        pass


    def show_table(self, title, dataframe):

        dialog = QDialog(self)

        dialog.setWindowTitle(title)

        dialog.resize(500, 400)

        table = QTableWidget()

        table.setRowCount(len(dataframe))

        table.setColumnCount(len(dataframe.columns))

        table.setHorizontalHeaderLabels(
            list(dataframe.columns)
        )

        for row in range(len(dataframe)):

            for column in range(len(dataframe.columns)):
                value = dataframe.iloc[row, column]

                item = QTableWidgetItem(str(value))

                table.setItem(row, column, item)

        table.resizeColumnsToContents()

        layout = QVBoxLayout()

        layout.addWidget(table)

        dialog.setLayout(layout)

        dialog.exec_()
        pass

    def show_nodes(self):

        self.show_table(
            "Node Information",
            self.model.nodes
        )
        pass

    def show_members(self):

        self.show_table(
            "Member Information",
            self.model.members
        )
        pass

    def export_png(self):

        filename, file_type = QFileDialog.getSaveFileName(
            self,
            "Export PNG",
            "",
            "PNG Files (*.png)"
        )

        if filename != "":

            if not filename.lower().endswith(".png"):
                filename = filename + ".png"

            self.frame_plot.export_figure(filename)

    def export_pdf(self):

        filename, file_type = QFileDialog.getSaveFileName(
            self,
            "Export PDF",
            "",
            "PDF Files (*.pdf)"
        )

        if filename != "":

            if not filename.lower().endswith(".pdf"):
                filename = filename + ".pdf"

            self.frame_plot.export_figure(filename)
