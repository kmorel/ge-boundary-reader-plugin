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

    @smproperty.stringvector(name="FileName")
    @smdomain.filelist()
    def SetFileName(self, fname):
        if self.FileName != fname:
            self.FileName = fname
            self.Modified()

    def GetFileName(self):
        return self.FileName
    
    def _display_name_from_filename(self, filename):
        base_name = os.path.basename(filename)
        if base_name.endswith(".fides.json"):
            base_name = base_name[:-len(".fides.json")]

        # Remove everything from the start through the first "bp_".
        marker = "bp_"
        marker_idx = base_name.find(marker)
        if marker_idx != -1:
            base_name = base_name[marker_idx + len(marker):]

        return base_name

    def _discover_files(self):
        base_dir = os.path.dirname(self.FileName)
        all_files = []

        is_aver = 'aver' in self.FileName
        for entry in os.listdir(base_dir):
            if entry.endswith("fides.json") and not entry.endswith("volume.fides.json"):
                fullpath = os.path.join(base_dir, entry)
                if os.path.isfile(fullpath):
                    if is_aver and 'aver' in entry:
                        all_files.append(fullpath)
                    elif not is_aver and 'aver' not in entry:
                        all_files.append(fullpath)

        # Keep ordering deterministic for stable pipeline behavior.
        all_files.sort()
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

        for index, file in enumerate(files):
            try:
                reader = vtkFidesReader()
                reader.SetFileName(file)
                reader.Update()

                group.AddInputConnection(reader.GetOutputPort())
                surface = self._display_name_from_filename(file)
                if (surface):
                    group.SetInputName(index, surface)

            except Exception as e:
                print(f"Failed to read {file}: {e}")

        # Execute grouping
        group.Update()

        # Copy result to output
        output = vtk.vtkDataObject.GetData(outInfo)
        output.ShallowCopy(group.GetOutputDataObject(0))
        number_of_datasets = output.GetNumberOfPartitionedDataSets()
        for i in range(number_of_datasets):
            name = output.GetMetaData(i).Get(vtk.vtkCompositeDataSet.NAME())
            if name.endswith("_mesh"):
                name = name[:-len("_mesh")]
            output.GetMetaData(i).Set(vtk.vtkCompositeDataSet.NAME(), name)
        return 1
