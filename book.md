# Technical Interaction Design: the book

The technical notes, as chapters instead of weeks. The chapters follow the order in which the class app, [todo-26](https://github.com/itu-tid/todo-26), was built, so each one starts from code the previous ones produced. Tool mechanics that do not change the app's code are in the appendices.

`python3 tools/build-pdfs.py --book` renders this file: `##` is a part, `###` a chapter, the links in a chapter's list are its notes, in order, and any other line under a chapter heading is printed on the chapter's opening page.

## Part I · An app in the browser

### 1 · Components and props

Code: [`week-01`](https://github.com/itu-tid/todo-26/tree/week-01)

- [Intro to React](Lectures/Technical/React/Intro-to-React.md)

### 2 · State, forms, and saving in the browser

Code: [`week-02`](https://github.com/itu-tid/todo-26/tree/week-02)

- [Hooks](Lectures/Technical/React/Hooks.md)
- [Component State](Lectures/Technical/React/Component-State.md)
- [Forms and Controlled Components](Lectures/Technical/React/Forms-and-Controlled-Components.md)
- [Conditional Rendering](Lectures/Technical/React/Conditional-Rendering.md)
- [useEffect and localStorage](Lectures/Technical/React/The-useEffect-Hook.md)

## Part II · Moving the data to a server

### 3 · Backends, and low-code backends

- [Backends and Low-Code Backends](Lectures/Technical/Backend/Backends-and-Low-Code-Backends.md)

### 4 · Replacing localStorage with a real database

Code: [`week-04`](https://github.com/itu-tid/todo-26/tree/week-04)

- [Replacing localStorage with a Real Database](Lectures/Technical/Backend/Backends-Low-Code-Backends-and-the-Parse-Platform.md)

### 5 · Users and permissions

Code: [`week-05`](https://github.com/itu-tid/todo-26/tree/week-05)

- [Authentication and Authorization in Parse](Lectures/Technical/Backend/Authorization-and-ACL-in-Parse.md)

### 6 · Relationships

Code: [`week-05`](https://github.com/itu-tid/todo-26/tree/week-05), then [`week-05-sharing`](https://github.com/itu-tid/todo-26/tree/week-05-sharing)

- [Relationships Between Object Classes](Lectures/Technical/Backend/Relationships-Between-Object-Classes.md)
- [Sharing a List Is a Many-to-Many Relationship](Lectures/Technical/Backend/Many-to-Many-Sharing-a-List.md)

### 7 · Remote data takes time

The bug this chapter names is in the code at [`week-05-sharing`](https://github.com/itu-tid/todo-26/tree/week-05-sharing): the list says *Nothing to do* while it is still loading. The fix arrives with the list page, in the next chapter.

- [The Three States of Remote Data](Lectures/Technical/React/The-Three-States-of-Remote-Data.md)

## Part III · Growing the app

### 8 · Pages and routes

Code: [`week-06-routing`](https://github.com/itu-tid/todo-26/tree/week-06-routing). The new `ListPage` is also where the app finally gets the loading and error states of the previous chapter.

- [Routing in React](Lectures/Technical/Routing/Routing-in-React.md)

### 9 · Organizing the code

Code: [`week-08-service-layer`](https://github.com/itu-tid/todo-26/tree/week-08-service-layer), then [`week-08-components`](https://github.com/itu-tid/todo-26/tree/week-08-components)

- [Pulling Out the Service Layer](Lectures/Technical/Structure/Pulling-Out-the-Service-Layer.md)
- [Code Organization](Lectures/Technical/Structure/Code-Organization.md)
- [Finding the Components](Lectures/Technical/Structure/Finding-the-Components.md)
- [Component-Extraction Cheatsheet](Lectures/Technical/Structure/Component-Extraction-Cheatsheet.md)

### 10 · Libraries

- [Libraries](Lectures/Technical/Tooling/Libraries.md)

## Part IV · In front of real users

### 11 · Installable apps

Code: [`week-11-installable`](https://github.com/itu-tid/todo-26/tree/week-11-installable)

- [Progressive Web Applications](Lectures/Technical/Tooling/Progressive-Web-Applications.md)

### 12 · When users break your app

- [When Users Break Your App](Lectures/Technical/Tooling/When-Users-Break-Your-App.md)

### 13 · The server does the work

Code: [`week-12-cloud-code`](https://github.com/itu-tid/todo-26/tree/week-12-cloud-code)

- [Running Code Server-Side](Lectures/Technical/Backend/Running-Code-Server-Side.md)
- [Efficient Communication with the Backend](Lectures/Technical/Backend/Efficient-Communication-with-the-Backend.md)

## Part V · React, a level deeper

### 14 · The render loop and custom hooks

- [The Render Loop and Stale State](Lectures/Technical/React/The-Render-Loop-and-Stale-State.md)
- [Custom Hooks](Lectures/Technical/React/Custom-Hooks.md)

### 15 · State shared across a subtree

The second note was not covered in class, and is for reading at home.

- [The useContext Hook](Lectures/Technical/React/The-useContext-Hook.md)
- [Extracting Components and Where the State Goes](Lectures/Technical/React/Extracting-Components-and-Where-the-State-Goes.md)

## Appendices

### A · Web basics

- [HTML, the Little You Need](TopUps/0-HTML-the-little-you-need.md)
- [JavaScript, the Language](TopUps/3-Javascript-the-Language.md)
- [Basics of CSS](TopUps/1-Basics-of-CSS.md)
- [Async Programming and Promises](TopUps/6-Async-Programming-and-Promises.md)
- [Coding Practices](TopUps/5-Coding-Practices.md)
- [Layouts and Responsiveness](TopUps/4-Layouts-and-Responsiveness.md)

### B · Tools

- [React Starter Kit](Lectures/Technical/React/React-Starter-Kit.md)
- [Collaboration with Git-Flow](Lectures/Technical/Tooling/Collaboration-with-Git-Flow.md)
- [Publishing Your App on GitHub Pages](Lectures/Technical/Tooling/Publishing-on-GitHub-Pages.md)

### C · Working in a group

- [Working as a Team](Project-Collaboration.md)
- [Coding Guidelines](Coding-Guidelines.md)

### D · The exam

- [Report Structure](Report-Structure.md)
- [Exam Structure](Exam-Structure.md)
