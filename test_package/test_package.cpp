// Creates one widget of every niguilib library (no display needed)
#include <iostream>

#include <QApplication>

#include <base/timage.h>                   // nicorelib::kipl, through niguilib::QtAddons
#include <imageviewerwidget.h>             // niguilib::QtAddons
#include <plotwidget.h>
#include <pixelsizedlg.h>                  // niguilib::QtImaging
#include <modulechainconfiguratorwidget.h> // niguilib::QtModuleConfigure
#include <readerform.h>                    // niguilib::ReaderGUI

int main(int argc, char *argv[])
{
    if (!qEnvironmentVariableIsSet("QT_QPA_PLATFORM"))
        qputenv("QT_QPA_PLATFORM", "offscreen");
    QApplication app(argc, argv);

    kipl::base::TImage<float, 2> img({8, 8});
    for (size_t i = 0; i < img.Size(); ++i)
        img[i] = static_cast<float>(i);

    QtAddons::ImageViewerWidget viewer;
    viewer.set_image(img.GetDataPtr(), img.dims());
    QtAddons::PlotWidget plot;
    PixelSizeDlg pixelSize;
    ModuleChainConfiguratorWidget modules;
    ReaderForm reader;

    const bool ok = modules.GetModules().empty() && !pixelSize.isVisible() && !reader.isVisible();
    std::cout << "niguilib test_package: Qt " << qVersion() << ", " << (ok ? "ok" : "failed") << std::endl;
    return ok ? 0 : 1;
}
