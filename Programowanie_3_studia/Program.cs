using System.Text;
using Programowanie_3_studia.Projekt6_Tlumacz;
using Programowanie_3_studia.Projekt6_Tlumacz.Files;
using Programowanie_3_studia.Projekt6_Tlumacz.Services;

namespace Programowanie_3_studia;

class Program
{
    static void Main()
    {
        Console.OutputEncoding = Encoding.UTF8;

        var projectFolder = Path.Combine(FindProjectFolder(), "Projekt6_Tlumacz");
        var inputFolder = Path.Combine(projectFolder, "ToTranslate");
        var outputFolder = Path.Combine(projectFolder, "Translated");

        var dictionary = FileManager.ReadDictionary(Path.Combine(projectFolder, "Data", "dictionary.json"));
        var manager = new TranslationManager(new Translator(dictionary));

        manager.TranslateFolder(inputFolder, outputFolder);

        PrintStatistics(manager);
    }

    static string FindProjectFolder()
    {
        var folder = new DirectoryInfo(AppContext.BaseDirectory);
        while (folder.GetFiles("*.csproj").Length == 0)
        {
            folder = folder.Parent!;
        }

        return folder.FullName;
    }

    static void PrintStatistics(TranslationManager manager)
    {
        Console.WriteLine();
        Console.WriteLine("Texts per client:");
        foreach (var (client, count) in manager.CountTextsPerClient())
        {
            Console.WriteLine($"  {client}: {count}");
        }

        Console.WriteLine("Average text length per client:");
        foreach (var (client, average) in manager.AverageTextLengthPerClient())
        {
            Console.WriteLine($"  {client}: {average:F1} characters");
        }
    }
}
