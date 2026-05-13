from paraview.util.vtkAlgorithm import *
import vtk
import os

# Import VTK-side classes
from vtkmodules.vtkCommonCore import vtkOutputWindow
from vtkmodules.vtkIOFides import vtkFidesReader
from vtkmodules.vtkFiltersGeneral import vtkGroupDataSetsFilter

@smproxy.reader(
    name="GENESIS Boundary Collection Reader",
    label="GENESIS Boundary Collection",
    extensions="json",
    file_description="JSON files"
)
class GENESISBoundaryCollectionReader(VTKPythonAlgorithmBase):
    def __init__(self):
        VTKPythonAlgorithmBase.__init__(
            self,
            nInputPorts=0,
            nOutputPorts=1,
            outputType="vtkPartitionedDataSetCollection"
        )
        self.FileName = None
        self._SurfaceNames = [
            'AIRFOIL',
            'BACK',
            'BOTTOM',
            'CYLINDER',
            'FRONT',
            'INLET',
            'OUTLET',
            'TOP',
        ]

    @smproperty.stringvector(name="FileName")
    @smdomain.filelist()
    def SetFileName(self, fname):
        if self.FileName != fname:
            self.FileName = fname
            self.Modified()

    def GetFileName(self):
        return self.FileName
    
    def _surface_in_filename(self, filename):
        for surface in self._SurfaceNames:
            if surface in filename:
                return surface
        return None

    def _discover_files(self):
        base_dir = os.path.dirname(self.FileName)
        base_name = os.path.basename(self.FileName)

        selected_name = self._surface_in_filename(base_name)
        if not selected_name:
            vtkOutputWindow.GetInstance().DisplayWarningText("GENESIS Boundary Collection Reader: The selected file does not appear to be a boundary file. It would be better to load this file with the Fides reader.\n\n")
            return [self.FileName]

        prefix, _, suffix = base_name.partition(selected_name)

        all_files = []
        for surface in self._SurfaceNames:
            fullpath = os.path.join(base_dir, prefix + surface + suffix)
            if os.path.exists(fullpath):
                all_files.append(fullpath)

        return all_files

    def RequestData(self, request, inInfo, outInfo):
        if not self.FileName:
            return 0

        files = self._discover_files()
        # print(f"Discovered files: {files}")

        if not files:
            return 0

        # Create VTK grouping filter
        group = vtkGroupDataSetsFilter()

        # Important: configure grouping behavior if needed
        # group.SetOutputTypeToPartitionedDataSetCollection()

        for index, file in enumerate(files):
            try:
                reader = vtkFidesReader()
                reader.SetFileName(file)
                reader.Update()

                group.AddInputConnection(reader.GetOutputPort())
                surface = self._surface_in_filename(file)
                if (surface):
                    group.SetInputName(index, surface)

            except Exception as e:
                print(f"Failed to read {f}: {e}")

        # Execute grouping
        group.Update()

        # Copy result to output
        output = vtk.vtkDataObject.GetData(outInfo)
        output.ShallowCopy(group.GetOutputDataObject(0))

        return 1
