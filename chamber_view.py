from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QTableWidget, QTableWidgetItem, QHeaderView, QMainWindow
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QColor, QBrush
import pyqtgraph as pg
import numpy as np
from theme import THEME, STYLES

class ChamberView(QMainWindow):
    def __init__(self, title, table_labels, graph_title, graph_color):
        super().__init__()
        self.setWindowTitle(title)
        self.resize(800, 600)
        self.setStyleSheet(STYLES)
        
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(20, 20, 20, 20)
        
        header = QLabel(title)
        header.setStyleSheet("font-size: 24px; font-weight: bold; color: white; margin-bottom: 10px;")
        layout.addWidget(header)
        
        split = QHBoxLayout()
        
        # Table
        self.table = self.create_data_table(table_labels)
        table_container = QFrame()
        table_container.setStyleSheet(f"background-color: {THEME['bg_panel']}; border: 1px solid {THEME['border']}; border-radius: 6px;")
        t_layout = QVBoxLayout(table_container)
        t_layout.addWidget(QLabel("LIVE METRICS"))
        t_layout.addWidget(self.table)
        split.addWidget(table_container, 1)
        
        # Graph
        self.graph = self.create_graph(graph_title, graph_color)
        graph_container = QFrame()
        graph_container.setStyleSheet(f"background-color: {THEME['bg_panel']}; border: 1px solid {THEME['border']}; border-radius: 6px;")
        g_layout = QVBoxLayout(graph_container)
        g_layout.addWidget(self.graph)
        split.addWidget(graph_container, 2)
        
        layout.addLayout(split)

        self.buffer_size = 100
        self.data_buffer = np.zeros(self.buffer_size)

    def create_data_table(self, row_labels):
        table = QTableWidget()
        table.setRowCount(len(row_labels))
        table.setColumnCount(3)
        table.setHorizontalHeaderLabels(["PARAMETER", "VALUE", "UNIT"])
        table.verticalHeader().setVisible(False)
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        table.setShowGrid(True)
        table.setAlternatingRowColors(True)
        table.setStyleSheet(f"alternate-background-color: {THEME['table_alt']};")
        for i, label in enumerate(row_labels):
            item_lbl = QTableWidgetItem(label)
            item_lbl.setFlags(Qt.ItemFlag.ItemIsEnabled)
            table.setItem(i, 0, item_lbl)
            item_val = QTableWidgetItem("--")
            item_val.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            item_val.setFont(QFont("Consolas", 12, QFont.Weight.Bold))
            table.setItem(i, 1, item_val)
            item_unit = QTableWidgetItem("-")
            item_unit.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            table.setItem(i, 2, item_unit)
        return table

    def create_graph(self, title, color):
        plot = pg.PlotWidget()
        plot.setBackground(THEME['bg_panel'])
        plot.setTitle(title, color="#aaa", size="10pt")
        plot.showGrid(x=True, y=True, alpha=0.2)
        plot.getAxis('left').setPen(color="#666")
        plot.getAxis('bottom').setPen(color="#666")
        curve = plot.plot(pen=pg.mkPen(color, width=2))
        plot.curve_ref = curve
        return plot

    def update_table_row(self, row, val, unit):
        self.table.item(row, 1).setText(f"{val:.2f}")
        self.table.item(row, 1).setForeground(QBrush(QColor(THEME['success'])))
        self.table.item(row, 2).setText(unit)

    def update_graph(self, val):
        self.data_buffer = np.roll(self.data_buffer, -1)
        self.data_buffer[-1] = val
        self.graph.curve_ref.setData(self.data_buffer)

