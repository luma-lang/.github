# Luma

[Install Luma](https://luma-lang.org/learn/get-started/) · [Language tour](https://luma-lang.org/learn/tour/) · [Reference](https://luma-lang.org/learn/reference/)

Luma is a systems programming language with TypeScript-style syntax. Run a
single file as a script, build a native executable for Linux, macOS or
Windows, or write firmware.

Save this as `scores.lm` and run `luma scores.lm`. It prints `39`.

```ts
const scores = [12, 8, 15, 4];
let total = 0;
for (const score of scores) {
    total += score;
}
println(total);
```

## Projects

- [Luma](https://github.com/luma-lang/luma) includes the compiler, command-line tools, language server and [examples](https://github.com/luma-lang/luma/tree/main/examples).
- [Libraries](https://github.com/luma-lang/library) cover JSON, networking, SQLite and PostgreSQL.
- [Lumora](https://github.com/luma-lang/lumora) is a web framework with routing and middleware.
- [Luma for VS Code](https://github.com/luma-lang/luma-vscode) adds completions, diagnostics, formatting and test commands.
- [Website](https://github.com/luma-lang/website) is the source for [luma-lang.org](https://luma-lang.org/) and its guides.

## Contributing

Open an issue or pull request in the relevant repository. For bugs, include
a small example, your operating system and the output of `luma -V`.
