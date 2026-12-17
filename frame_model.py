# final submission
import pandas as pd
import numpy as np


class FrameModel:

    def __init__(self):

        self.nodes = pd.DataFrame()
        self.members = pd.DataFrame()
        self.displacements = pd.DataFrame()
        self.times = []
    filename = "Frame.xlsx"

    def load_excel(self,filename):

        self.nodes = pd.read_excel(
            filename, sheet_name="Nodes"
        )

        self.members = pd.read_excel(
            filename, sheet_name="Members"
        )

        self.displacements = pd.read_excel(
            filename, sheet_name="Displacements"
        )

        self.times = sorted(
            self.displacements["time"].unique()
        )


    def get_times(self):

        return self.times


    def get_node_coordinates(self, nodeID):

        node = self.nodes.loc[
            self.nodes["ID"] == nodeID
        ].iloc[0]

        X = node["X"]
        Y = node["Y"]

        return np.array([X, Y])


    def get_node_displacement(self, nodeID, time):

        displacement = self.displacements.loc[
            (self.displacements["nodeID"] == nodeID)
            & (self.displacements["time"] == time)
        ].iloc[0]

        Ux = displacement["Ux"]
        Uy = displacement["Uy"]
        theta = displacement["theta"]

        return np.array([Ux, Uy, theta])


    def get_deformed_node(self, nodeID, time, scale):

        coordinates = self.get_node_coordinates(nodeID)

        displacement = self.get_node_displacement(
            nodeID, time
        )

        X = coordinates[0]
        Y = coordinates[1]

        Ux = displacement[0]
        Uy = displacement[1]

        X_new = X + scale * Ux
        Y_new = Y + scale * Uy

        return np.array([X_new, Y_new])


    def get_undeformed_member(self, memberID):

        member = self.members.loc[
            self.members["ID"] == memberID
        ].iloc[0]

        startID = member["startNodeID"]
        endID = member["endNodeID"]

        start = self.get_node_coordinates(startID)
        end = self.get_node_coordinates(endID)

        X = np.array([start[0], end[0]])
        Y = np.array([start[1], end[1]])

        return X, Y


    def get_deformed_member(self, memberID, time, scale):

            # find the member in the members section

            member = self.members.loc[
                self.members["ID"] == memberID
                ].iloc[0]

            startID = member["startNodeID"]
            endID = member["endNodeID"]

            # get original node coordinates

            Xi, Yi = self.get_node_coordinates(startID)
            Xj, Yj = self.get_node_coordinates(endID)

            # calc member length

            dx = Xj - Xi
            dy = Yj - Yi

            L = np.sqrt(dx ** 2 + dy ** 2)

            if L == 0:
                raise ValueError("Member has zero length.")

            # calc direction cosines

            c = dx / L
            s = dy / L

            # get global nodal displacements

            Uxi, Uyi, theta_i = self.get_node_displacement(
                startID, time
            )

            Uxj, Uyj, theta_j = self.get_node_displacement(
                endID, time
            )

            # convert to local nodal displacements

            ui = c * Uxi + s * Uyi
            vi = -s * Uxi + c * Uyi

            uj = c * Uxj + s * Uyj
            vj = -s * Uxj + c * Uyj

            # create 20 points along the member

            z = np.linspace(0, 1, 20)

            X = []
            Y = []

            # calc the deformation at each point using shape functions

            for point in z:
                # shape functions

                N1 = 1 - 3 * point ** 2 + 2 * point ** 3

                N2 = L * (
                        point - 2 * point ** 2 + point ** 3
                )

                N3 = 3 * point ** 2 - 2 * point ** 3

                N4 = L * (
                        -point ** 2 + point ** 3
                )

                # local axial displacement

                u = (1 - point) * ui + point * uj

                # local transverse displacement

                v = (
                        N1 * vi + N2 * theta_i
                        + N3 * vj + N4 * theta_j
                )

                # now convert back to global displacements

                Ux = c * u - s * v
                Uy = s * u + c * v

                # original coordinates of point

                X_original = Xi + point * dx
                Y_original = Yi + point * dy

                # deformed coordinates of point

                X_new = X_original + scale * Ux
                Y_new = Y_original + scale * Uy

                # add coordinates to lists

                X.append(X_new)
                Y.append(Y_new)

            return X, Y