use std::io::{self, Write};
use std::vec::Vec;

#[derive(Debug)]
enum Operator {
    Plus,
    Minus,
    Star,
    Slash,
    Dee,
}

#[derive(Debug)]
enum Paren {
    Left,
    Right,
}

#[derive(Debug)]
enum Token {
    Whitespace,
    Operator(Operator),
    Digit(u8),
    Paren(Paren),
    Bad(char),
}

fn tokenize_string(s: &str) -> Vec<Token> {
    let mut chars = s.chars().peekable();
    let mut tokens = Vec::new();
    loop {
        match chars.next() {
            Some(' ') => tokens.push(Token::Whitespace),
            Some('\t') => tokens.push(Token::Whitespace),
            Some('\n') => tokens.push(Token::Whitespace),
            Some('\r') => tokens.push(Token::Whitespace),
            Some('+') => tokens.push(Token::Operator(Operator::Plus)),
            Some('-') => tokens.push(Token::Operator(Operator::Minus)),
            Some('*') => tokens.push(Token::Operator(Operator::Star)),
            Some('/') => tokens.push(Token::Operator(Operator::Slash)),
            Some('d') => tokens.push(Token::Operator(Operator::Dee)),
            Some('0') => tokens.push(Token::Digit(0)),
            Some('1') => tokens.push(Token::Digit(1)),
            Some('2') => tokens.push(Token::Digit(2)),
            Some('3') => tokens.push(Token::Digit(3)),
            Some('4') => tokens.push(Token::Digit(4)),
            Some('5') => tokens.push(Token::Digit(5)),
            Some('6') => tokens.push(Token::Digit(6)),
            Some('7') => tokens.push(Token::Digit(7)),
            Some('8') => tokens.push(Token::Digit(8)),
            Some('9') => tokens.push(Token::Digit(9)),
            Some('(') => tokens.push(Token::Paren(Paren::Left)),
            Some(')') => tokens.push(Token::Paren(Paren::Right)),
            Some(c) => tokens.push(Token::Bad(c)),
            None => break,
        }
    }
    tokens
}

fn process_input(line: &str) -> String {
    let tokens = tokenize_string(line);
    format!("{:?}", tokens)
}

fn main() {

    loop {

        // Print prompt and flush stdout to force immediate printing
        print!("]] ");
        io::stdout().flush().unwrap();

        // Read input line from the user
        let mut line= String::new();
        io::stdin().read_line(&mut line).unwrap();

        // Process the input and print the output
        let output = process_input(&line);
        println!("{}", output);

    }
}
