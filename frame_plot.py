# final submission
from PyQt5.QtWidgets import QWidget, QGridLayout

from matplotlib.figure import Figure

from matplotlib.backends.backend_qt5agg import (
    FigureCanvasQTAgg as FigureCanvas
)


class FramePlot(QWidget):

    def __init__(self, model):

        super().__init__()

        self.model = model

        self.figure = Figure()

        self.canvas = FigureCanvas(self.figure)

        self.axes = self.figure.subplots()

        layout = QGridLayout()

        layout.addWidget(self.canvas, 0, 0)

        self.setLayout(layout)


    def plot_frame(self, time, scale,
                   show_undeformed, show_deformed,
                   label_nodes, label_members):

        # clear any previous plot

        self.axes.clear()


        # plot members

        for memberID in self.model.members["ID"]:

            if show_undeformed:

                X, Y = self.model.get_undeformed_member(
                    memberID
                )

                self.axes.plot(X, Y, color="black", linewidth=2.5)


            if show_deformed:

                X, Y = self.model.get_deformed_member(
                    memberID, time, scale
                )

                self.axes.plot(X, Y, color="red", linewidth=2.5)


        # plot nodes

        for nodeID in self.model.nodes["ID"]:

            if show_undeformed:

                X, Y = self.model.get_node_coordinates(
                    nodeID
                )

                self.axes.plot(X, Y, "ko", markersize=6)


            if show_deformed:

                X, Y = self.model.get_deformed_node(
                    nodeID, time, scale
                )

                self.axes.plot(X, Y, "ro", markersize=6)


        # label nodes

        if label_nodes:

            for nodeID in self.model.nodes["ID"]:

                if show_undeformed:

                    X, Y = self.model.get_node_coordinates(
                        nodeID
                    )

                elif show_deformed:

                    X, Y = self.model.get_deformed_node(
                        nodeID, time, scale
                    )

                else:

                    continue

                self.axes.annotate(
                    str(nodeID),
                    (X, Y),
                    xytext=(5, 0),
                    textcoords="offset points",
                    fontsize=15
                )


        # label members

        if label_members:

            for memberID in self.model.members["ID"]:

                if show_undeformed:

                    X, Y = self.model.get_undeformed_member(
                        memberID
                    )

                    X_mid = (X[0] + X[-1]) / 2
                    Y_mid = (Y[0] + Y[-1]) / 2

                elif show_deformed:

                    X, Y = self.model.get_deformed_member(
                        memberID, time, scale
                    )

                    # get average the two central points

                    X_mid = (X[9] + X[10]) / 2
                    Y_mid = (Y[9] + Y[10]) / 2

                else:

                    continue

                self.axes.annotate(
                    str(memberID),
                    (X_mid, Y_mid),
                    xytext=(5, 5),
                    textcoords="offset points",
                    fontsize=15,
                    color="blue"
                )


        # plot formatting

        self.axes.set_xlabel("X (m)", fontsize=16, fontweight="bold")
        self.axes.set_ylabel("Y (m)", fontsize=16, fontweight="bold")

        self.axes.tick_params(axis="both", labelsize=14)

        self.axes.set_aspect("equal")

        self.axes.grid(True)

        self.axes.set_title(
            "Frame at time = " + str(time) + " s",
            fontsize=20,
            fontweight="bold"
        )


        # update the figure

        self.canvas.draw()


    def export_figure(self, filename):

        self.figure.savefig(filename)