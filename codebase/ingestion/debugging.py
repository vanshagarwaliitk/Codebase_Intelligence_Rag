from tree_sitter import Language, Parser
import tree_sitter_cpp


CPP_LANGUAGE = Language(tree_sitter_cpp.language())

parser = Parser(CPP_LANGUAGE)


code = r'''
llvm::Value* CodeGenerator::generateOrBinaryExpression(BinaryExpr* expr){
    llvm::Value* lhs = generateExpression(expr->left);
    llvm::BasicBlock* rhsblock = llvm::BasicBlock::Create(
        context,
        "rhs",
        currentFunction
    );
    llvm::BasicBlock* trueblock = llvm::BasicBlock::Create(
        context,
        "true",
        currentFunction
    );
    llvm::BasicBlock* mergeblock = llvm::BasicBlock::Create(
        context,
        "merge",
        currentFunction
    );
    builder.CreateCondBr(
        lhs,
        trueblock,
        rhsblock
    );
    builder.SetInsertPoint(rhsblock);
    llvm::Value* rhs = generateExpression(expr->right);
    builder.CreateCondBr(
        rhs,
        trueblock,
        mergeblock
    );
    builder.SetInsertPoint(trueblock);
    builder.CreateBr(mergeblock);
    builder.SetInsertPoint(mergeblock);
    llvm::PHINode* phi = builder.CreatePHI(
        llvm::Type::getInt1Ty(context),
        2,
        "lortmp"
    );
    phi->addIncoming(
        llvm::ConstantInt::getTrue(context),
        trueblock
    );
    phi->addIncoming(
        llvm::ConstantInt::getFalse(context),
        rhsblock
    );
    return phi;
}
'''


tree = parser.parse(code.encode("utf-8"))


# Print the Tree-sitter syntax tree
print(tree.root_node)