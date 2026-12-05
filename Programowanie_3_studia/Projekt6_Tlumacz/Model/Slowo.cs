namespace Programowanie_3_studia.Projekt6_Tlumacz.Model;

/// <summary>Para słów PL -> EN przechowywana w słowniku.</summary>
public class Slowo
{
    public string Polskie { get; }
    public string Angielskie { get; }

    public Slowo(string polskie, string angielskie)
    {
        if (string.IsNullOrWhiteSpace(polskie)) throw new ArgumentException("Puste słowo polskie.", nameof(polskie));
        if (string.IsNullOrWhiteSpace(angielskie)) throw new ArgumentException("Puste słowo angielskie.", nameof(angielskie));

        Polskie = polskie.Trim().ToLowerInvariant();
        Angielskie = angielskie.Trim().ToLowerInvariant();
    }

    public override string ToString() => $"{Polskie} -> {Angielskie}";
}
