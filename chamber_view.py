from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QTableWidget, QTableWidgetItem, QHeaderView, QPushButton
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QColor, QBrush
import pyqtgraph as pg
import numpy as np
from theme import THEME, STYLES

class ChamberView(QWidget):
    def __init__(self, title, table_labels, graphs_config, next_callback=None, next_label=None):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)
        
        # Header Row (Title + Next Button)
        header_row = QHBoxLayout()
        header = QLabel(title)
        header.setStyleSheet("font-size: 26px; font-weight: bold; color: white;")
        header_row.addWidget(header)
        header_row.addStretch()
        
        if next_callback and next_label:
            btn_next = QPushButton(f"Next: {next_label} →")
            btn_next.setProperty("class", "NextStepBtn")
            btn_next.setCursor(Qt.CursorShape.PointingHandCursor)
            btn_next.clicked.connect(next_callback)
            header_row.addWidget(btn_next)
            
        layout.addLayout(header_row)
        
        split = QHBoxLayout()
        
        # Table (Left Side)
        self.table = self.create_data_table(table_labels)
        table_container = QFrame()
        table_container.setProperty("class", "GraphCard") # Reuse styling
        t_layout = QVBoxLayout(table_container)
        t_layout.setContentsMargins(15, 15, 15, 15)
        lbl_metrics = QLabel("LIVE METRICS")
        lbl_metrics.setStyleSheet(f"color: {THEME['text_dim']}; font-weight: bold; font-size: 12px; letter-spacing: 1px;")
        t_layout.addWidget(lbl_metrics)
        t_layout.addWidget(self.table)
        split.addWidget(table_container, 1)
        
        # Graphs Container (Right Side)
        graphs_frame = QFrame()
        graphs_frame.setProperty("class", "GraphCard")
        g_layout = QVBoxLayout(graphs_frame)
        g_layout.setContentsMargins(15, 15, 15, 15)
        
        self.graphs = []
        self.buffer_size = 100
        
        # Create graphs dynamically
        if isinstance(graphs_config, dict):
             graphs_config = [graphs_config]

        for config in graphs_config:
            plot_widget, curve_ref = self.create_graph(config.get("title", "Graph"), config.get("color", "#FFF"))
            data_buffer = np.zeros(self.buffer_size)
            self.graphs.append({"widget": plot_widget, "curve": curve_ref, "buffer": data_buffer})
            g_layout.addWidget(plot_widget)
            
        split.addWidget(graphs_frame, 2)
        layout.addLayout(split)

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
        return plot, curve

    def update_table_row(self, row, val, unit):
        self.table.item(row, 1).setText(f"{val:.2f}")
        self.table.item(row, 1).setForeground(QBrush(QColor(THEME['success'])))
        self.table.item(row, 2).setText(unit)

    def update_graph(self, graph_index, val):
        if 0 <= graph_index < len(self.graphs):
            g = self.graphs[graph_index]
            g["buffer"] = np.roll(g["buffer"], -1)
            g["buffer"][-1] = val
            g["curve"].setData(g["buffer"])

