use std::{env, fs, process};

fn main() {
    let args: Vec<String> = env::args().collect();
    if args.len() != 3 || (args[1] != "1" && args[1] != "2") {
        eprintln!("usage: day@DAY@ PART INPUT");
        process::exit(2);
    }
    let _input = fs::read_to_string(&args[2]).unwrap_or_else(|error| {
        eprintln!("{error}");
        process::exit(1);
    });
    eprintln!("Write day @DAY@ part {} by hand", args[1]);
    process::exit(2);
}
